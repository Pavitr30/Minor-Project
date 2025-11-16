import React, { useState } from 'react';
import axios from 'axios';
import './SteganographyForm.css';

// Use relative URL in production (nginx proxy), absolute in development
const API_BASE_URL = process.env.REACT_APP_API_URL || 
  (process.env.NODE_ENV === 'production' ? '' : 'http://localhost:5000');

function SteganographyForm() {
  const [operation, setOperation] = useState('encrypt');
  const [fileType, setFileType] = useState('image');
  const [file, setFile] = useState(null);
  const [message, setMessage] = useState('');
  const [key, setKey] = useState('');
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState(null);
  const [error, setError] = useState(null);

  const handleFileChange = (e) => {
    const selectedFile = e.target.files[0];
    if (selectedFile) {
      setFile(selectedFile);
      setError(null);
    }
  };

  const clearForm = () => {
    setFile(null);
    setMessage('');
    setKey('');
    // Reset file input
    const fileInput = document.getElementById('file');
    if (fileInput) {
      fileInput.value = '';
    }
    // Clear result and error messages
    setResult(null);
    setError(null);
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setResult(null);

    if (!file) {
      setError('Please select a file');
      return;
    }

    if (operation === 'encrypt' && !message) {
      setError('Please enter a message to encrypt');
      return;
    }

    if (fileType === 'video' && !key) {
      setError('Key is required for video operations');
      return;
    }

    setLoading(true);

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('file_type', fileType);
      
      if (operation === 'encrypt') {
        formData.append('message', message);
        if (key) {
          formData.append('key', key);
        }

        const response = await axios.post(`${API_BASE_URL}/encrypt`, formData, {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
          responseType: 'blob',
        });

        // Create download link
        const url = window.URL.createObjectURL(new Blob([response.data]));
        const link = document.createElement('a');
        link.href = url;
        const contentDisposition = response.headers['content-disposition'];
        let filename = 'stego_file';
        if (contentDisposition) {
          const filenameMatch = contentDisposition.match(/filename="?(.+)"?/);
          if (filenameMatch) {
            filename = filenameMatch[1];
          }
        }
        link.setAttribute('download', filename);
        document.body.appendChild(link);
        link.click();
        link.remove();
        window.URL.revokeObjectURL(url);

        setResult('File encrypted successfully! Download started.');
        // Clear form after successful encryption
        setTimeout(() => {
          clearForm();
        }, 1500);
      } else {
        if (key) {
          formData.append('key', key);
        }

        const response = await axios.post(`${API_BASE_URL}/decrypt`, formData, {
          headers: {
            'Content-Type': 'multipart/form-data',
          },
        });

        setResult(`Decrypted message: ${response.data.message}`);
        // Clear form after successful decryption
        setTimeout(() => {
          clearForm();
        }, 1500);
      }
    } catch (err) {
      if (err.response) {
        setError(err.response.data.error || 'An error occurred');
      } else {
        setError('Network error. Please check if the backend is running.');
      }
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="steganography-form-container">
      <div className="form-card">
        <div className="operation-tabs">
          <button
            className={`tab ${operation === 'encrypt' ? 'active' : ''}`}
            onClick={() => {
              setOperation('encrypt');
              setResult(null);
              setError(null);
            }}
          >
            🔒 Encrypt (Hide Message)
          </button>
          <button
            className={`tab ${operation === 'decrypt' ? 'active' : ''}`}
            onClick={() => {
              setOperation('decrypt');
              setResult(null);
              setError(null);
            }}
          >
            🔓 Decrypt (Extract Message)
          </button>
        </div>

        <form onSubmit={handleSubmit} className="steganography-form">
          <div className="form-group">
            <label htmlFor="fileType">File Type:</label>
            <select
              id="fileType"
              value={fileType}
              onChange={(e) => {
                setFileType(e.target.value);
                setResult(null);
                setError(null);
              }}
              className="form-control"
            >
              <option value="image">Image (PNG, JPG, JPEG)</option>
              <option value="audio">Audio (WAV)</option>
              <option value="video">Video (MP4)</option>
              <option value="text">Text (TXT)</option>
            </select>
          </div>

          <div className="form-group">
            <label htmlFor="file">Select File:</label>
            <input
              type="file"
              id="file"
              accept={
                fileType === 'image'
                  ? '.png,.jpg,.jpeg'
                  : fileType === 'audio'
                  ? '.wav'
                  : fileType === 'video'
                  ? '.mp4'
                  : '.txt'
              }
              onChange={handleFileChange}
              className="form-control"
              required
            />
            {file && (
              <div className="file-info">
                Selected: {file.name} ({(file.size / 1024).toFixed(2)} KB)
              </div>
            )}
          </div>

          {operation === 'encrypt' && (
            <div className="form-group">
              <label htmlFor="message">Message to Hide:</label>
              <textarea
                id="message"
                value={message}
                onChange={(e) => setMessage(e.target.value)}
                className="form-control"
                rows="4"
                placeholder="Enter your secret message here..."
                required
              />
            </div>
          )}

          {(fileType === 'video' || operation === 'decrypt') && (
            <div className="form-group">
              <label htmlFor="key">
                Encryption Key {fileType === 'video' ? '(Required)' : '(Optional)'}:
              </label>
              <input
                type="text"
                id="key"
                value={key}
                onChange={(e) => setKey(e.target.value)}
                className="form-control"
                placeholder="Enter encryption key"
                required={fileType === 'video'}
              />
            </div>
          )}

          {error && <div className="error-message">{error}</div>}
          {result && <div className="success-message">{result}</div>}

          <button
            type="submit"
            className="submit-button"
            disabled={loading}
          >
            {loading ? 'Processing...' : operation === 'encrypt' ? 'Encrypt & Download' : 'Decrypt'}
          </button>
        </form>
      </div>

      <div className="info-card">
        <h3>📖 How to Use</h3>
        <ul>
          <li>
            <strong>Encrypt:</strong> Upload a cover file, enter your secret message, and download
            the stego file with the hidden message.
          </li>
          <li>
            <strong>Decrypt:</strong> Upload a stego file to extract the hidden message.
          </li>
          <li>
            <strong>Video Files:</strong> Require an encryption key for both encrypt and decrypt
            operations.
          </li>
          <li>
            <strong>Supported Formats:</strong> Images (PNG, JPG), Audio (WAV), Video (MP4), Text
            (TXT)
          </li>
        </ul>
      </div>
    </div>
  );
}

export default SteganographyForm;

