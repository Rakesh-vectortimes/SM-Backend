# 🎥 Social Media Video Downloader

A lightweight FastAPI-based web API that allows you to download videos from various platforms such as YouTube, TikTok, Facebook, Instagram, Twitter, and more. This API uses the powerful yt-dlp tool to fetch videos and streams them directly to the client without storing them on the server. Perfect for integration with mobile apps, web clients, or educational tools.

## ✅ Features

- 🚀 FastAPI-based RESTful API
- 🎞️ Download videos from YouTube and many social media sites
- 🎚️ Select video resolution (360p, 720p, 1080p, etc.)
- 🧾 Video filename auto-renamed to original title
- 📥 Streams videos directly to the browser/download manager
- 📱 Ready for frontend and mobile (Flutter, React, etc.)
- ☁️ Works with free hosting platforms like Glitch, Render, Railway

## 📦 Installation

### Clone the repository:
```bash
git clone https://github.com/yasirali646/social-media-video-downloader.git
cd social-media-video-downloader
```

### Install Dependencies (Using uv)
```bash
uv venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
uv add fastapi uvicorn yt-dlp python-multipart python-dotenv
```

### Alternative: Using pip
```bash
python -m venv .venv
source .venv/bin/activate  # or .venv\Scripts\activate on Windows
pip install fastapi uvicorn yt-dlp python-multipart python-dotenv
```

## 🚀 Run the App

```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`

## 📚 API Endpoints

### Root Endpoint
```
GET /
```
Returns API information and available endpoints.

### Get Video Information
```
GET /info?url=<video_url>
```
Returns video metadata including title, duration, thumbnail, and available formats.

**Example:**
```bash
curl "http://localhost:8000/info?url=https://www.youtube.com/watch?v=dQw4w9WgXcQ"
```

### Download Video
```
GET /download?url=<video_url>&resolution=<resolution>
```

**Parameters:**
- `url` (required): Video URL from supported platforms
- `resolution` (optional): Video resolution (default: "best")
  - Options: `best`, `worst`, `360p`, `720p`, `1080p`, etc.

**Example:**
```bash
curl "http://localhost:8000/download?url=https://www.youtube.com/watch?v=dQw4w9WgXcQ&resolution=720p" -o video.mp4
```

### Health Check
```
GET /health
```
Returns API health status.

## 🌐 Supported Platforms

This API supports all platforms that yt-dlp supports, including:
- YouTube
- TikTok
- Facebook
- Instagram
- Twitter/X
- Vimeo
- Dailymotion
- And many more...

## 📖 API Documentation

Once the server is running, visit:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

## 🔧 Configuration

Create a `.env` file in the root directory for environment-specific configurations:

```env
# Optional: Configure CORS origins
ALLOWED_ORIGINS=http://localhost:3000,http://localhost:8080
```

## 🛠️ Development

### Running in Development Mode
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --reload
```

### Running in Production
```bash
uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
```

## 📝 License

This project is open source and available under the MIT License.

## 🤝 Contributing

Contributions, issues, and feature requests are welcome!

## ⚠️ Disclaimer

This tool is for educational purposes only. Please respect the terms of service of the platforms you're downloading from and copyright laws in your jurisdiction.

