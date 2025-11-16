from flask import Flask, request, jsonify, send_file, after_this_request
from flask_cors import CORS
import os
import cv2
import numpy as np
import wave
import glob
import base64
import string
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

def looks_printable(s, threshold=0.95):
    """Return True if `s` has mostly printable characters."""
    if s is None:
        return False
    if len(s) == 0:
        return True
    printable_count = 0
    for ch in s:
        # treat common whitespace as printable
        if ch in '\r\n\t':
            printable_count += 1
        elif ch in string.printable:
            printable_count += 1
    return (printable_count / len(s)) >= threshold

# Modified txt_encode to work with file content and return output
def txt_encode_api(text, cover_text_content, output_filename):
    """Encode text into cover text using ZWC characters"""
    if not text or not cover_text_content:
        return None
    
    try:
        # Convert text to binary
        binary = ''.join(format(ord(c), '08b') for c in text)
        # Add a simple end marker
        binary += '11111111'  # End marker (all 1s = 255)
        
        words = cover_text_content.split()
        if len(words) == 0:
            return None
        
        # ZWC character mapping
        zwc_map = {'00': '\u200C', '01': '\u202C', '10': '\u200E', '11': '\u202D'}
        
        output_path = os.path.join(OUTPUT_FOLDER, output_filename)
        
        with open(output_path, 'w', encoding='utf-8') as f:
            bit_idx = 0
            word_idx = 0
            
            while word_idx < len(words) and bit_idx < len(binary):
                word = words[word_idx]
                zwc_chars = ''
                
                # Encode up to 6 ZWC characters per word (12 bits)
                for _ in range(6):
                    if bit_idx + 2 <= len(binary):
                        two_bits = binary[bit_idx:bit_idx+2]
                        zwc_chars += zwc_map[two_bits]
                        bit_idx += 2
                    else:
                        break
                
                # Write word with embedded ZWC
                f.write(word + zwc_chars + ' ')
                word_idx += 1
            
            # Write remaining words unchanged
            while word_idx < len(words):
                f.write(words[word_idx] + ' ')
                word_idx += 1
        
        return output_path
    except Exception as e:
        if 'output_path' in locals() and os.path.exists(output_path):
            try:
                os.remove(output_path)
            except:
                pass
        return None

# Modified decode_txt_data to work with file content
def decode_txt_data_api(stego_content):
    """Decode text from stego content using ZWC characters"""
    if not stego_content or not stego_content.strip():
        return None
    
    try:
        # Reverse ZWC mapping
        zwc_reverse = {'\u200C': '00', '\u202C': '01', '\u200E': '10', '\u202D': '11'}
        
        # Extract all binary data from ZWC characters
        binary = ''
        for char in stego_content:
            if char in zwc_reverse:
                binary += zwc_reverse[char]
        
        if len(binary) < 8:
            return None
        
        # Decode binary to characters
        result = ''
        for i in range(0, len(binary) - 7, 8):  # Process 8 bits at a time
            byte = binary[i:i+8]
            if len(byte) == 8:
                char_val = int(byte, 2)
                # Check for end marker (255)
                if char_val == 255:
                    break
                # Accept any byte (0-255) and map to chr
                try:
                    result += chr(char_val)
                except:
                    break
        
        return result if result else None
    except Exception as e:
        return None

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
        # Use a stable LSB approach:
        frame_bytes[j] = (frame_bytes[j] & 0xFE) | result[i]
        j = j + 1
        if j >= len(frame_bytes):
            break
    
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
        extracted += res[-1]
        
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
def embed_api(frame, data, key=None):
    """Embed plaintext message in frame LSB"""
    if not data or len(data) == 0:
        raise ValueError('Data to encode is empty')
    
    try:
        # Convert text to binary with end marker
        binary = ''.join(format(ord(c), '08b') for c in data)
        binary += '11111111'  # End marker (255)
        
        # Make a copy of the frame
        frame_copy = frame.copy().astype(np.uint8)
        
        bit_idx = 0
        for row in frame_copy:
            for pixel in row:
                if bit_idx < len(binary):
                    # Embed in B channel LSB
                    pixel[0] = (pixel[0] & 0xFE) | int(binary[bit_idx])
                    bit_idx += 1
                if bit_idx < len(binary):
                    # Embed in G channel LSB
                    pixel[1] = (pixel[1] & 0xFE) | int(binary[bit_idx])
                    bit_idx += 1
                if bit_idx < len(binary):
                    # Embed in R channel LSB
                    pixel[2] = (pixel[2] & 0xFE) | int(binary[bit_idx])
                    bit_idx += 1
                if bit_idx >= len(binary):
                    break
            if bit_idx >= len(binary):
                break
        
        return frame_copy
    except Exception as e:
        raise ValueError(f'Embedding failed: {str(e)}')

# Modified extract function to return message
def extract_api(frame, key=None):
    """Extract plaintext message from frame LSB"""
    if frame is None:
        return None
    
    try:
        if not isinstance(frame, np.ndarray):
            return None
        if len(frame.shape) != 3 or frame.shape[2] < 3:
            return None
        
        # Extract LSBs from all pixels
        bits = ''
        for row in frame:
            for pixel in row:
                # Extract LSB from each channel (B, G, R)
                bits += str(pixel[0] & 1)
                bits += str(pixel[1] & 1)
                bits += str(pixel[2] & 1)
                
                if len(bits) > 100000:  # Safety limit
                    break
            if len(bits) > 100000:
                break
        
        if len(bits) < 40:  # Minimum 5 bytes
            return None
        
        # Convert bits to characters
        message = ''
        for i in range(0, len(bits) - 7, 8):
            byte = bits[i:i+8]
            if len(byte) == 8:
                try:
                    val = int(byte, 2)
                    # End marker
                    if val == 255:
                        break
                    message += chr(val)
                except:
                    break
        
        return message if message else None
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
        ctext = ctext + chr(int(c))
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
        dtext = dtext + chr(int(c))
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

        # If key provided, encrypt the message BEFORE embedding
        # Note: encryption_api returns a str where each character's ord is 0-255
        message_for_embedding = message
        if key:
            try:
                cipher_text = encryption_api(message, key)  # str of 0..255 codepoints
            except Exception as e:
                return jsonify({'error': f'Encryption failed: {str(e)}'}), 500

            # For text cover files, base64-encode the ciphertext so embedding in a text file
            # stays ASCII-safe. For binary containers (image/audio/video), we embed raw ciphertext.
            if file_type == 'text':
                # Convert cipher_text (str codepoints) to bytes then base64
                cipher_bytes = bytes([ord(c) for c in cipher_text])
                message_for_embedding = base64.b64encode(cipher_bytes).decode('ascii')
            else:
                # Use the raw ciphertext string (which may contain non-printable characters)
                message_for_embedding = cipher_text

        if file_type == 'image':
            img = cv2.imread(input_path, cv2.IMREAD_COLOR)
            if img is None:
                return jsonify({'error': 'Invalid image file or file could not be read'}), 400
            # Ensure image has 3 channels (BGR)
            if len(img.shape) != 3 or img.shape[2] != 3:
                return jsonify({'error': 'Image must have 3 color channels (BGR). Grayscale or other formats are not supported.'}), 400
            output_path = encode_img_data_api(img, message_for_embedding, output_filename)
        
        elif file_type == 'audio':
            output_path = encode_aud_data_api(input_path, message_for_embedding, output_filename)
        
        elif file_type == 'video':
            cap = cv2.VideoCapture(input_path)
            if not cap.isOpened():
                return jsonify({'error': 'Could not open video file'}), 400
            
            frame_width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            frame_height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            fps = cap.get(cv2.CAP_PROP_FPS) or 25.0
            
            # Try different codecs - use H264 if available, fallback to mp4v
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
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
                    # Embed data in first frame (use message_for_embedding)
                    modified_frame = embed_api(frame, message_for_embedding)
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
            
            # If encryption was used and we used base64 for message_for_embedding, its length changed.
            # Recompute capacity based on cover words and message_for_embedding length:
            word_count = len(cover_text.split())
            total_bits = word_count * 12
            # Reserve 12 bits for delimiter
            available_bits = total_bits - 12
            max_chars = available_bits // 8
            if len(message_for_embedding) > max_chars:
                return jsonify({'error': f'Message too long. Maximum {max_chars} characters allowed for this cover file (has {word_count} words).'}), 400
            
            output_path = txt_encode_api(message_for_embedding, cover_text, output_filename)
            if output_path is None:
                return jsonify({'error': 'Text encoding failed. Please check your input and try again.'}), 500
        
        else:
            return jsonify({'error': 'Unsupported file type'}), 400
        
        # Clear input files immediately (we keep outputs until after response)
        clear_cache(clear_outputs=False)
        
        @after_this_request
        def clear_output_cache(response):
            try:
                clear_cache(clear_outputs=True)
            except:
                pass
            return response
        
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
            img = cv2.imread(input_path, cv2.IMREAD_COLOR)
            if img is None:
                return jsonify({'error': 'Invalid image file or file could not be read'}), 400
            message = decode_img_data_api(img)
            if message is None:
                ext = filename.rsplit('.', 1)[1].lower() if '.' in filename else ''
                if ext in ['jpg', 'jpeg']:
                    return jsonify({'error': 'JPG/JPEG files use lossy compression which destroys steganographic data. Please use the PNG version of the stego file (files are saved as PNG during encryption).'}), 400
        
        elif file_type == 'audio':
            message = decode_aud_data_api(input_path)
        
        elif file_type == 'video':
            cap = cv2.VideoCapture(input_path)
            if not cap.isOpened():
                return jsonify({'error': 'Could not open video file'}), 400
            
            frame_number = 0
            message = None
            max_frames_to_check = 10
            while(cap.isOpened() and frame_number < max_frames_to_check):
                frame_number += 1
                ret, frame = cap.read()
                if ret == False:
                    break
                if frame is None:
                    continue
                if len(frame.shape) != 3 or frame.shape[2] != 3:
                    continue
                try:
                    message = extract_api(frame)
                    if message is not None and len(message) > 0:
                        break
                except Exception:
                    continue
            cap.release()
            
            if message is None or len(message) == 0:
                return jsonify({'error': 'No message found in video. Make sure the video file is a valid stego file.'}), 404
        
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

        # If a key was provided, attempt decryption
        final_plain = None
        raw_extracted = message  # keep original extracted content (may be base64 for text case)
        try:
            if key:
                if file_type == 'text':
                    # message is base64-encoded ciphertext when encryption was used
                    try:
                        cipher_bytes = base64.b64decode(message)
                    except Exception as e:
                        # cannot base64-decode -> likely the message was not encrypted with key previously
                        return jsonify({'error': 'Failed to base64-decode stego text content for decryption. Perhaps the file was not encrypted with a key or it is corrupted.'}), 400
                    # Convert bytes to str with codepoints 0..255 to pass to decryption_api
                    cipher_str = ''.join(chr(b) for b in cipher_bytes)
                    final_plain = decryption_api(cipher_str, key)
                else:
                    # image/audio/video: message is the raw ciphertext string (chr bytes)
                    final_plain = decryption_api(message, key)
            else:
                final_plain = message
        except Exception as e:
            # If decryption fails, return raw extracted data encoded safely
            raw_b64 = base64.b64encode(bytes([ord(c) for c in raw_extracted])).decode('ascii')
            clear_cache()
            return jsonify({
                'error': 'Decryption attempted but failed.',
                'raw_extracted_base64': raw_b64
            }), 200

        # If final_plain contains mostly printable characters, return it.
        if final_plain is None:
            clear_cache()
            return jsonify({'error': 'No message found after processing'}), 404

        if looks_printable(final_plain):
            clear_cache()
            return jsonify({'message': final_plain})
        else:
            # Not printable: return base64 of final_plain so client can decode safely
            final_b64 = base64.b64encode(bytes([ord(c) for c in final_plain])).decode('ascii')
            clear_cache()
            return jsonify({
                'message_base64': final_b64,
                'note': 'Decrypted payload contains non-printable bytes. base64-decode message_base64 to retrieve raw bytes.'
            }), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/health', methods=['GET'])
def health():
    return jsonify({'status': 'ok'})

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
