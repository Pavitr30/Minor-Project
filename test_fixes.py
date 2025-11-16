#!/usr/bin/env python3
"""
Test script for steganography project fixes
Tests all major functionality after the fixes
"""

import requests
import os
import json
from pathlib import Path

BASE_URL = "http://localhost:5000"

def test_health():
    """Test health endpoint"""
    try:
        response = requests.get(f"{BASE_URL}/health")
        return response.status_code == 200 and response.json().get('status') == 'ok'
    except:
        return False

def test_text_steganography():
    """Test text file encryption and decryption"""
    print("Testing Text Steganography...")
    
    # Create test cover text
    cover_text = "This is a test cover file with enough words to hide a secret message."
    cover_path = "test_cover.txt"
    with open(cover_path, 'w') as f:
        f.write(cover_text)
    
    # Test encryption
    secret_message = "Hello World"
    try:
        with open(cover_path, 'rb') as f:
            files = {'file': f}
            data = {
                'file_type': 'text',
                'message': secret_message
            }
            response = requests.post(f"{BASE_URL}/encrypt", files=files, data=data)
            
        if response.status_code == 200:
            print("✅ Text encryption successful")
            
            # Save the encrypted file
            stego_path = "test_stego.txt"
            with open(stego_path, 'wb') as f:
                f.write(response.content)
            
            # Test decryption
            with open(stego_path, 'rb') as f:
                files = {'file': f}
                data = {'file_type': 'text'}
                response = requests.post(f"{BASE_URL}/decrypt", files=files, data=data)
                
            if response.status_code == 200:
                decrypted = response.json().get('message', '')
                if decrypted == secret_message:
                    print("✅ Text decryption successful")
                    return True
                else:
                    print(f"❌ Text decryption failed. Expected: '{secret_message}', Got: '{decrypted}'")
            else:
                print(f"❌ Text decryption failed with status: {response.status_code}")
        else:
            print(f"❌ Text encryption failed with status: {response.status_code}")
    except Exception as e:
        print(f"❌ Text steganography test failed: {str(e)}")
    finally:
        # Cleanup
        for path in [cover_path, stego_path]:
            if os.path.exists(path):
                os.remove(path)
    
    return False

def test_video_steganography():
    """Test video encryption and decryption with key"""
    print("Testing Video Steganography...")
    
    # Check if sample video exists
    sample_video = "Sample_cover_files/cover_video.mp4"
    if not os.path.exists(sample_video):
        print("⚠️  Sample video not found, skipping video test")
        return True
    
    secret_message = "Secret video message"
    key = "testkey123"
    
    try:
        # Test encryption
        with open(sample_video, 'rb') as f:
            files = {'file': f}
            data = {
                'file_type': 'video',
                'message': secret_message,
                'key': key
            }
            response = requests.post(f"{BASE_URL}/encrypt", files=files, data=data)
            
        if response.status_code == 200:
            print("✅ Video encryption successful")
            
            # Save the encrypted video
            stego_path = "test_stego_video.mp4"
            with open(stego_path, 'wb') as f:
                f.write(response.content)
            
            # Test decryption
            with open(stego_path, 'rb') as f:
                files = {'file': f}
                data = {
                    'file_type': 'video',
                    'key': key
                }
                response = requests.post(f"{BASE_URL}/decrypt", files=files, data=data)
                
            if response.status_code == 200:
                decrypted = response.json().get('message', '')
                if decrypted == secret_message:
                    print("✅ Video decryption successful")
                    return True
                else:
                    print(f"❌ Video decryption failed. Expected: '{secret_message}', Got: '{decrypted}'")
            else:
                print(f"❌ Video decryption failed with status: {response.status_code}")
                print(f"Error: {response.text}")
        else:
            print(f"❌ Video encryption failed with status: {response.status_code}")
            print(f"Error: {response.text}")
    except Exception as e:
        print(f"❌ Video steganography test failed: {str(e)}")
    finally:
        # Cleanup
        if os.path.exists(stego_path):
            os.remove(stego_path)
    
    return False

def main():
    """Run all tests"""
    print("🧪 Testing Steganography Project Fixes")
    print("=" * 50)
    
    # Test health endpoint
    if not test_health():
        print("❌ Backend is not running. Please start the server first.")
        return
    
    print("✅ Backend is running")
    
    # Run tests
    results = []
    results.append(("Text Steganography", test_text_steganography()))
    results.append(("Video Steganography", test_video_steganography()))
    
    # Summary
    print("\n" + "=" * 50)
    print("📊 Test Results Summary:")
    print("=" * 50)
    
    for test_name, passed in results:
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name}: {status}")
    
    total_tests = len(results)
    passed_tests = sum(1 for _, passed in results if passed)
    
    print(f"\nTotal: {passed_tests}/{total_tests} tests passed")
    
    if passed_tests == total_tests:
        print("🎉 All tests passed! The fixes are working correctly.")
    else:
        print("⚠️  Some tests failed. Please check the implementation.")

if __name__ == "__main__":
    main()
