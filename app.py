from flask import Flask, request, jsonify, send_file, after_this_request
from flask_cors import CORS
import os
import cv2
import numpy as np
import wave
import glob
from werkzeug.utils import secure_filename
from Steganography import (
    msgtobinary, KSA, PRGA, preparing_key_array
)

def BinaryToDecimal(binary):
    """Convert binary string to decimal integer"""
    try:
        return int(binary, 2)
    except ValueError:
        return 0

app = Flask(__name__)
CORS(app)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size

UPLOAD_FOLDER = 'uploads'
OUTPUT_FOLDER = 'outputs'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'wav', 'mp4', 'txt', 'mp3'}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(OUTPUT_FOLDER, exist_ok=True)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

def clear_cache(clear_outputs=True):
    """Clear cache from uploads and outputs folders after successful operations"""
    try:
        # Always clear uploads folder (input files)
        upload_files = glob.glob(os.path.join(UPLOAD_FOLDER, '*'))
        for file_path in upload_files:
            try:
                if os.path.isfile(file_path):
                    os.remove(file_path)
            except Exception:
                pass
        
        # Optionally clear outputs folder (output files)
        if clear_outputs:
            output_files = glob.glob(os.path.join(OUTPUT_FOLDER, '*'))
            for file_path in output_files:
                try:
                    if os.path.isfile(file_path):
                        os.remove(file_path)
                except Exception:
                    pass
    except Exception:
        # Silently fail if cache clearing fails
        pass

def get_file_type(filename):
    ext = filename.rsplit('.', 1)[1].lower()
    if ext in ['png', 'jpg', 'jpeg']:
        return 'image'
    elif ext in ['wav', 'mp3']:
        return 'audio'
    elif ext == 'mp4':
        return 'video'
    elif ext == 'txt':
        return 'text'
    return None

# Modified txt_encode to work with file content and return output
def txt_encode_api(text, cover_text_content, output_filename):
    if not text or not cover_text_content:
        return None
    
    l = len(text)
    i = 0
    add = ''
    while i < l:
        t = ord(text[i])
        if(t >= 32 and t <= 64):
            t1 = t + 48
            t2 = t1 ^ 170
            res = bin(t2)[2:].zfill(8)
            add += "0011" + res
        else:
            t1 = t - 48
            t2 = t1 ^ 170
            res = bin(t2)[2:].zfill(8)
            add += "0110" + res
        i += 1
    
    add += "111111111111"  # Add delimiter
    res1 = add
    output_path = os.path.join(OUTPUT_FOLDER, output_filename)
    
    try:
        file3 = open(output_path, 'w', encoding='utf-8')
        words = cover_text_content.split()
        
        if len(words) == 0:
            return None
        
        ZWC = {'00': u'\u200C', '01': u'\u202C', '11': u'\u202D', '10': u'\u200E'}
        
        word_idx = 0
        bit_idx = 0
        
        while word_idx < len(words) and bit_idx < len(res1):
            word = words[word_idx]
            HM_SK = ''
            
            # Extract 12 bits (6 ZWC characters) at a time
            for _ in range(6):
                if bit_idx + 1 < len(res1):
                    two_bits = res1[bit_idx:bit_idx+2]
                    if two_bits in ZWC:
                        HM_SK += ZWC[two_bits]
                    bit_idx += 2
                else:
                    break
            
            # Write word with embedded ZWC characters
            if HM_SK:
                file3.write(word + HM_SK)
            else:
                file3.write(word)
            file3.write(" ")
            word_idx += 1
        
        # Write remaining words as-is
        while word_idx < len(words):
            file3.write(words[word_idx])
            file3.write(" ")
            word_idx += 1
        
        file3.close()
        return output_path
    except Exception as e:
        # Clean up file if error occurs
        if os.path.exists(output_path):
            os.remove(output_path)
        return None

# Modified decode_txt_data to work with file content
def decode_txt_data_api(stego_content):
    if not stego_content or not stego_content.strip():
        return None
        
    ZWC_reverse = {u'\u200C': "00", u'\u202C': "01", u'\u202D': "11", u'\u200E': "10"}
    temp = ''
    delimiter_found = False
    
    # Process each word to extract binary data
    words = stego_content.split()
    for word in words:
        binary_extract = ""
        # Extract ZWC characters from the word
        for letter in word:
            if letter in ZWC_reverse:
                binary_extract += ZWC_reverse[letter]
        
        # Check if we found the delimiter in this word
        if binary_extract == "111111111111":
            delimiter_found = True
            break
        
        # Add extracted binary if not empty
        if binary_extract:
            temp += binary_extract
            # Check if delimiter is now in temp
            if "111111111111" in temp:
                delimiter_pos = temp.find("111111111111")
                temp = temp[:delimiter_pos]
                delimiter_found = True
                break
    
    if not temp or not delimiter_found:
        return None
    
    # Decode the binary data
    i = 0
    a = 0
    b = 4
    c = 4
    d = 12
    final = ''
    
    while i < len(temp):
        # Check bounds
        if b > len(temp) or d > len(temp):
            break
        
        t3 = temp[a:b]
        if len(t3) < 4:
            break
        
        t4 = temp[c:d]
        if len(t4) < 8:
            break
        
        # Decode based on prefix
        if t3 == '0110':
            try:
                decimal_data = BinaryToDecimal(t4)
                result_char = chr((decimal_data ^ 170) + 48)
                final += result_char
            except (ValueError, OverflowError):
                # Invalid character, but continue processing
                break
        elif t3 == '0011':
            try:
                decimal_data = BinaryToDecimal(t4)
                result_char = chr((decimal_data ^ 170) - 48)
                final += result_char
            except (ValueError, OverflowError):
                # Invalid character, but continue processing
                break
        else:
            # Invalid prefix, stop processing
            break
        
        # Move to next segment
        a += 12
        b += 12
        i += 12
        c += 12
        d += 12
    
    return final if final else None

# Modified encode_img_data to work with file uploads
def encode_img_data_api(img, data, output_filename):
    if (len(data) == 0):
        raise ValueError('Data entered to be encoded is empty')
    
    no_of_bytes = (img.shape[0] * img.shape[1] * 3) // 8
    
    if(len(data) > no_of_bytes):
        raise ValueError("Insufficient bytes Error, Need Bigger Image or give Less Data !!")
    
    data += '*^*^*'
    binary_data = msgtobinary(data)
    length_data = len(binary_data)
    index_data = 0
    
    for i in img:
        for pixel in i:
            r, g, b = msgtobinary(pixel)
            if index_data < length_data:
                pixel[0] = int(r[:-1] + binary_data[index_data], 2)
                index_data += 1
            if index_data < length_data:
                pixel[1] = int(g[:-1] + binary_data[index_data], 2)
                index_data += 1
            if index_data < length_data:
                pixel[2] = int(b[:-1] + binary_data[index_data], 2)
                index_data += 1
            if index_data >= length_data:
                break
    
    output_path = os.path.join(OUTPUT_FOLDER, output_filename)
    # Save as PNG to preserve LSB data (JPG compression loses steganographic data)
    cv2.imwrite(output_path, img)
    return output_path

# Modified decode_img_data to return the message
def decode_img_data_api(img):
    data_binary = ""
    for i in img:
        for pixel in i:
            r, g, b = msgtobinary(pixel)
            data_binary += r[-1]
            data_binary += g[-1]
            data_binary += b[-1]
            # Check every 8 bits if we have enough data
            if len(data_binary) >= 40:  # At least 5 characters (delimiter is 5 chars)
                total_bytes = [data_binary[j: j+8] for j in range(0, len(data_binary), 8)]
                decoded_data = ""
                for byte in total_bytes:
                    if len(byte) == 8:
                        try:
                            decoded_data += chr(int(byte, 2))
                            if len(decoded_data) >= 5 and decoded_data[-5:] == "*^*^*":
                                return decoded_data[:-5]
                        except (ValueError, OverflowError):
                            # Skip invalid byte sequences (can happen with compressed JPG)
                            continue
            # Early exit optimization: if we've processed enough pixels and haven't found delimiter
            # and data_binary is getting very long, it might be a corrupted file
            if len(data_binary) > 100000:  # Safety limit to prevent infinite loops
                break
    return None

# Modified encode_aud_data to work with file uploads
def encode_aud_data_api(input_path, data, output_filename):
    song = wave.open(input_path, mode='rb')
    nframes = song.getnframes()
    frames = song.readframes(nframes)
    frame_list = list(frames)
    frame_bytes = bytearray(frame_list)
    
    data = data + '*^*^*'
    result = []
    for c in data:
        bits = bin(ord(c))[2:].zfill(8)
        result.extend([int(b) for b in bits])
    
    j = 0
    for i in range(0, len(result), 1):
        res = bin(frame_bytes[j])[2:].zfill(8)
        if res[len(res)-4] == result[i]:
            frame_bytes[j] = (frame_bytes[j] & 253)
        else:
            frame_bytes[j] = (frame_bytes[j] & 253) | 2
            frame_bytes[j] = (frame_bytes[j] & 254) | result[i]
        j = j + 1
    
    frame_modified = bytes(frame_bytes)
    output_path = os.path.join(OUTPUT_FOLDER, output_filename)
    
    with wave.open(output_path, 'wb') as fd:
        fd.setparams(song.getparams())
        fd.writeframes(frame_modified)
    song.close()
    return output_path

# Modified decode_aud_data to return the message
def decode_aud_data_api(input_path):
    song = wave.open(input_path, mode='rb')
    nframes = song.getnframes()
    frames = song.readframes(nframes)
    frame_list = list(frames)
    frame_bytes = bytearray(frame_list)
    
    extracted = ""
    for i in range(len(frame_bytes)):
        res = bin(frame_bytes[i])[2:].zfill(8)
        if res[len(res)-2] == '0':
            extracted += res[len(res)-4]
        else:
            extracted += res[len(res)-1]
        
        # Check every 8 bits if we have enough data
        if len(extracted) >= 40:  # At least 5 characters (delimiter is 5 chars)
            all_bytes = [extracted[j: j+8] for j in range(0, len(extracted), 8)]
            decoded_data = ""
            for byte in all_bytes:
                if len(byte) == 8:
                    decoded_data += chr(int(byte, 2))
                    if len(decoded_data) >= 5 and decoded_data[-5:] == "*^*^*":
                        song.close()
                        return decoded_data[:-5]
    song.close()
    return None

# Modified embed function to work with API
def embed_api(frame, data, key):
    data = encryption_api(data, key)
    if (len(data) == 0):
        raise ValueError('Data entered to be encoded is empty')
    
    data += '*^*^*'
    binary_data = msgtobinary(data)
    length_data = len(binary_data)
    index_data = 0
    
    # Make a copy of the frame to avoid modifying the original
    frame_copy = frame.copy()
    
    for i in frame_copy:
        for pixel in i:
            r, g, b = msgtobinary(pixel)
            if index_data < length_data:
                pixel[0] = int(r[:-1] + binary_data[index_data], 2)
                index_data += 1
            if index_data < length_data:
                pixel[1] = int(g[:-1] + binary_data[index_data], 2)
                index_data += 1
            if index_data < length_data:
                pixel[2] = int(b[:-1] + binary_data[index_data], 2)
                index_data += 1
            if index_data >= length_data:
                break
        if index_data >= length_data:
            break
    return frame_copy

# Modified extract function to return message
def extract_api(frame, key):
    if frame is None:
        return None
    
    try:
        # Ensure frame has proper shape
        if not isinstance(frame, np.ndarray):
            return None
        if len(frame.shape) < 2:
            return None
        
        # Handle both 3-channel and 4-channel (BGRA) frames
        if len(frame.shape) == 3 and frame.shape[2] >= 3:
            pass  # Valid frame
        else:
            return None
        
        data_binary = ""
        for i in frame:
            for pixel in i:
                r, g, b = msgtobinary(pixel)
                data_binary += r[-1]
                data_binary += g[-1]
                data_binary += b[-1]
                # Check every 8 bits if we have enough data
                if len(data_binary) >= 40:  # At least 5 characters (delimiter is 5 chars)
                    total_bytes = [data_binary[j: j+8] for j in range(0, len(data_binary), 8)]
                    decoded_data = ""
                    for byte in total_bytes:
                        if len(byte) == 8:
                            try:
                                decoded_data += chr(int(byte, 2))
                                if len(decoded_data) >= 5 and decoded_data[-5:] == "*^*^*":
                                    final_decoded_msg = decoded_data[:-5]
                                    try:
                                        if key and len(key.strip()) > 0:
                                            final_decoded_msg = decryption_api(final_decoded_msg, key)
                                        if final_decoded_msg and len(final_decoded_msg) > 0:
                                            return final_decoded_msg
                                        else:
                                            return None
                                    except Exception as e:
                                        # Decryption failed, might be wrong key or corrupted data
                                        return None
                            except (ValueError, OverflowError):
                                continue
                # Safety limit to prevent infinite loops
                if len(data_binary) > 100000:
                    break
        return None
    except Exception as e:
        return None

# Modified encryption to accept key as parameter
def encryption_api(plaintext, key):
    key = preparing_key_array(key)
    S = KSA(key)
    keystream = np.array(PRGA(S, len(plaintext)))
    plaintext = np.array([ord(i) for i in plaintext])
    cipher = keystream ^ plaintext
    ctext = ''
    for c in cipher:
        ctext = ctext + chr(c)
    return ctext

# Modified decryption to accept key as parameter
def decryption_api(ciphertext, key):
    key = preparing_key_array(key)
    S = KSA(key)
    keystream = np.array(PRGA(S, len(ciphertext)))
    ciphertext = np.array([ord(i) for i in ciphertext])
    decoded = keystream ^ ciphertext
    dtext = ''
    for c in decoded:
        dtext = dtext + chr(c)
    return dtext

@app.route('/encrypt', methods=['POST'])
def encrypt():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        message = request.form.get('message', '')
        file_type = request.form.get('file_type', '')
        key = request.form.get('key', '')
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed'}), 400
        
        if not message:
            return jsonify({'error': 'No message provided'}), 400
        
        filename = secure_filename(file.filename)
        input_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(input_path)
        
        file_type = get_file_type(filename) if not file_type else file_type
        # For images, we save as PNG to preserve LSB data, so update extension
        if file_type == 'image':
            base_name = filename.rsplit('.', 1)[0]
            output_filename = 'stego_' + base_name + '.png'
        else:
            output_filename = 'stego_' + filename
        
        if file_type == 'image':
            img = cv2.imread(input_path, cv2.IMREAD_COLOR)
            if img is None:
                return jsonify({'error': 'Invalid image file or file could not be read'}), 400
            # Ensure image has 3 channels (BGR)
            if len(img.shape) != 3 or img.shape[2] != 3:
                return jsonify({'error': 'Image must have 3 color channels (BGR). Grayscale or other formats are not supported.'}), 400
            output_path = encode_img_data_api(img, message, output_filename)
        
        elif file_type == 'audio':
            output_path = encode_aud_data_api(input_path, message, output_filename)
        
        elif file_type == 'video':
            if not key:
                return jsonify({'error': 'Key required for video encryption'}), 400
            cap = cv2.VideoCapture(input_path)
            if not cap.isOpened():
                return jsonify({'error': 'Could not open video file'}), 400
            
            frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
            
            # Try different codecs - use H264 if available, fallback to mp4v
            # H264 is better for preserving quality
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            # Try H264 first (better quality preservation)
            try:
                test_path = os.path.join(OUTPUT_FOLDER, 'test_codec.mp4')
                test_writer = cv2.VideoWriter(test_path, cv2.VideoWriter_fourcc(*'H264'), fps, (frame_width, frame_height))
                if test_writer.isOpened():
                    fourcc = cv2.VideoWriter_fourcc(*'H264')
                    test_writer.release()
                    if os.path.exists(test_path):
                        os.remove(test_path)
            except:
                pass
            
            size = (frame_width, frame_height)
            output_path = os.path.join(OUTPUT_FOLDER, output_filename)
            out = cv2.VideoWriter(output_path, fourcc, fps, size)
            
            if not out.isOpened():
                return jsonify({'error': 'Could not create output video file. Check codec support.'}), 500
            
            # Use first frame for embedding
            frame_number = 0
            while(cap.isOpened()):
                frame_number += 1
                ret, frame = cap.read()
                if ret == False:
                    break
                if frame is None:
                    continue
                if frame_number == 1:
                    # Embed data in first frame
                    modified_frame = embed_api(frame, message, key)
                    out.write(modified_frame)
                else:
                    out.write(frame)
            cap.release()
            out.release()
        
        elif file_type == 'text':
            try:
                with open(input_path, 'r', encoding='utf-8') as f:
                    cover_text = f.read()
            except Exception as e:
                return jsonify({'error': f'Could not read cover text file: {str(e)}'}), 400
            
            if not cover_text.strip():
                return jsonify({'error': 'Cover text file is empty'}), 400
            
            # Validate message length - check against word count
            # Each character needs 12 bits, and each word can hold 12 bits (6 ZWC characters)
            word_count = len(cover_text.split())
            # Maximum characters = word_count (each word can encode 1 character)
            max_chars = word_count
            if len(message) > max_chars:
                return jsonify({'error': f'Message too long. Maximum {max_chars} characters allowed for this cover file (has {word_count} words).'}), 400
            
            output_path = txt_encode_api(message, cover_text, output_filename)
            if output_path is None:
                return jsonify({'error': 'Text encoding failed. Please check your input and try again.'}), 500
        
        else:
            return jsonify({'error': 'Unsupported file type'}), 400
        
        # Clear input files immediately
        clear_cache(clear_outputs=False)
        
        # Clear output files after response is sent
        @after_this_request
        def clear_output_cache(response):
            try:
                clear_cache(clear_outputs=True)
            except:
                pass
            return response
        
        # Send file
        return send_file(output_path, as_attachment=True, download_name=output_filename)
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/decrypt', methods=['POST'])
def decrypt():
    try:
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        file_type = request.form.get('file_type', '')
        key = request.form.get('key', '')
        
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        if not allowed_file(file.filename):
            return jsonify({'error': 'File type not allowed'}), 400
        
        filename = secure_filename(file.filename)
        input_path = os.path.join(UPLOAD_FOLDER, filename)
        file.save(input_path)
        
        file_type = get_file_type(filename) if not file_type else file_type
        message = None
        
        if file_type == 'image':
            # Read image with unchanged flag to preserve all channels
            # For JPG files, we need to handle lossy compression - if file was saved as PNG
            # but has .jpg extension, it should still work. However, true JPG compression
            # will destroy LSB data, so we try to read it anyway.
            img = cv2.imread(input_path, cv2.IMREAD_COLOR)
            if img is None:
                return jsonify({'error': 'Invalid image file or file could not be read'}), 400
            message = decode_img_data_api(img)
            if message is None:
                # Check if it's a JPG file - JPG compression destroys LSB data
                ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
                if ext in ['jpg', 'jpeg']:
                    return jsonify({'error': 'JPG/JPEG files use lossy compression which destroys steganographic data. Please use the PNG version of the stego file (files are saved as PNG during encryption).'}), 400
        
        elif file_type == 'audio':
            message = decode_aud_data_api(input_path)
        
        elif file_type == 'video':
            if not key:
                return jsonify({'error': 'Key required for video decryption'}), 400
            cap = cv2.VideoCapture(input_path)
            if not cap.isOpened():
                return jsonify({'error': 'Could not open video file'}), 400
            
            frame_number = 0
            message = None
            # Check first few frames (message is embedded in first frame, but check up to 10 frames for safety)
            max_frames_to_check = 10
            while(cap.isOpened() and frame_number < max_frames_to_check):
                frame_number += 1
                ret, frame = cap.read()
                if ret == False:
                    break
                if frame is None:
                    continue
                # Ensure frame has correct shape
                if len(frame.shape) != 3 or frame.shape[2] != 3:
                    continue
                # Try to extract message from this frame
                try:
                    message = extract_api(frame, key)
                    if message is not None and len(message) > 0:
                        break
                except Exception as e:
                    # Continue to next frame if extraction fails
                    continue
            cap.release()
            
            if message is None or len(message) == 0:
                return jsonify({'error': 'No message found in video. Make sure you used the correct encryption key and the video file is a valid stego file.'}), 404
        
        elif file_type == 'text':
            try:
                with open(input_path, 'r', encoding='utf-8') as f:
                    stego_content = f.read()
            except Exception as e:
                return jsonify({'error': f'Could not read stego text file: {str(e)}'}), 400
            
            if not stego_content.strip():
                return jsonify({'error': 'Stego text file is empty'}), 400
                
            message = decode_txt_data_api(stego_content)
            if message is None:
                return jsonify({'error': 'No message found in text file or the file is corrupted. Please ensure you are using a valid stego text file.'}), 404
        
        else:
            return jsonify({'error': 'Unsupported file type'}), 400
        
        if message is None:
            return jsonify({'error': 'No message found in file'}), 404
        
        # Clear cache after successful decryption
        clear_cache()
        return jsonify({'message': message})
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

