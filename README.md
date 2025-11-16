# Steganography Web Application

A full-stack web application for hiding and extracting secret messages in images, audio, video, and text files using steganography techniques.

## 🚀 Quick Start

```bash
docker-compose up --build
```

Then open **http://localhost:3000** in your browser.

## Features

- 🔒 **Encrypt (Hide Messages)**: Embed secret messages into cover files
- 🔓 **Decrypt (Extract Messages)**: Extract hidden messages from stego files
- 📁 **Multiple File Types**: Support for images, audio, video, and text files
- 🎨 **Modern UI**: Clean and intuitive React.js interface
- 🐳 **Dockerized**: Fully containerized for easy deployment

## Project Structure

```
.
├── Steganography.py          # Original Python steganography logic
├── app.py                    # Flask backend API
├── requirements.txt          # Python dependencies
├── Dockerfile.backend        # Backend Dockerfile
├── Dockerfile.frontend       # Frontend Dockerfile
├── docker-compose.yml        # Docker Compose configuration
├── frontend/                 # React frontend
│   ├── src/
│   │   ├── components/
│   │   ├── App.js
│   │   └── index.js
│   ├── public/
│   └── package.json
└── Sample_cover_files/       # Sample cover files
```

## Prerequisites

- Docker and Docker Compose installed on your system
- For local development: Python 3.9+ and Node.js 18+

## Quick Start with Docker

1. **Clone or navigate to the project directory**

2. **Build and run the application:**
   ```bash
   docker-compose up --build
   ```

3. **Access the application:**
   - Frontend: http://localhost:3000
   - Backend API: http://localhost:5000

4. **Stop the application:**
   ```bash
   docker-compose down
   ```

## API Endpoints

### POST /encrypt
Encrypts a message into a cover file.

**Request:**
- `file`: Cover file (image/audio/video/text)
- `message`: Secret message to hide
- `file_type`: Type of file (image/audio/video/text)
- `key`: Encryption key (required for video)

**Response:**
- Returns the stego file as download

### POST /decrypt
Decrypts a message from a stego file.

**Request:**
- `file`: Stego file
- `file_type`: Type of file (image/audio/video/text)
- `key`: Encryption key (required for video)

**Response:**
```json
{
  "message": "extracted secret message"
}
```

### GET /health
Health check endpoint.

## Supported File Types

- **Images**: PNG, JPG, JPEG
- **Audio**: WAV
- **Video**: MP4 (requires encryption key)
- **Text**: TXT

## Local Development

### Backend Setup

1. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the Flask server:
   ```bash
   python app.py
   ```

### Frontend Setup

1. Navigate to frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Start the development server:
   ```bash
   npm start
   ```

4. The app will open at http://localhost:3000

## Usage

1. **Encrypt a Message:**
   - Select "Encrypt (Hide Message)" tab
   - Choose file type
   - Upload a cover file
   - Enter your secret message
   - (For video) Enter encryption key
   - Click "Encrypt & Download"
   - The stego file will be downloaded automatically

2. **Decrypt a Message:**
   - Select "Decrypt (Extract Message)" tab
   - Choose file type
   - Upload the stego file
   - (For video) Enter the encryption key
   - Click "Decrypt"
   - The extracted message will be displayed

## Notes

- The original Python steganography logic (`Steganography.py`) remains unchanged
- Video steganography requires an encryption key for both encrypt and decrypt operations
- Make sure cover files are large enough to accommodate your message
- The application uses LSB (Least Significant Bit) steganography for images and videos

## Troubleshooting

- **Backend not responding**: Check if port 5000 is available or run `docker-compose logs backend`
- **Frontend not loading**: Check if port 3000 is available or run `docker-compose logs frontend`
- **File upload errors**: Ensure file type matches the selected option
- **Video decryption fails**: Verify the encryption key is correct
- **Port conflicts**: Modify ports in `docker-compose.yml` if 3000 or 5000 are in use
- **Build issues**: Run `docker-compose build --no-cache` to rebuild without cache

## License

This project is for educational purposes.

