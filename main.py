"""
Social Media Video Downloader API
A FastAPI-based web API for downloading videos from various platforms.
"""

import os
import shutil
import tempfile
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
import yt_dlp
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

app = FastAPI(
    title="Social Media Video Downloader API",
    description="Download videos from YouTube, TikTok, Facebook, Instagram, Twitter, and more",
    version="1.0.0"
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this based on your needs
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_video_info(url: str) -> dict:
    """Extract video information without downloading."""
    ydl_opts = {
        'quiet': True,
        'no_warnings': True,
    }
    
    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return {
                'title': info.get('title', 'video'),
                'duration': info.get('duration', 0),
                'thumbnail': info.get('thumbnail', ''),
                'formats': []
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to extract video info: {str(e)}")


def sanitize_filename(filename: str) -> str:
    """Sanitize filename to remove invalid characters."""
    invalid_chars = '<>:"/\\|?*'
    for char in invalid_chars:
        filename = filename.replace(char, '_')
    return filename[:200]  # Limit length


@app.get("/")
async def root():
    """Root endpoint with API information."""
    return {
        "message": "Social Media Video Downloader API",
        "version": "1.0.0",
        "endpoints": {
            "info": "/info?url=<video_url>",
            "download": "/download?url=<video_url>&resolution=<resolution>"
        }
    }


@app.get("/info")
async def get_info(url: str = Query(..., description="Video URL to get information")):
    """
    Get video information without downloading.
    
    Returns title, duration, thumbnail, and available formats.
    """
    try:
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
        }
        
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            
            # Extract available formats
            formats = []
            if 'formats' in info:
                for fmt in info['formats']:
                    if fmt.get('vcodec') != 'none':  # Video formats only
                        formats.append({
                            'format_id': fmt.get('format_id'),
                            'resolution': fmt.get('resolution', 'unknown'),
                            'ext': fmt.get('ext', 'unknown'),
                            'filesize': fmt.get('filesize'),
                            'fps': fmt.get('fps'),
                        })
            
            return {
                'title': info.get('title', 'video'),
                'duration': info.get('duration', 0),
                'thumbnail': info.get('thumbnail', ''),
                'uploader': info.get('uploader', ''),
                'view_count': info.get('view_count', 0),
                'formats': formats
            }
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to extract video info: {str(e)}")


@app.get("/download")
async def download_video(
    url: str = Query(..., description="Video URL to download"),
    resolution: Optional[str] = Query("best", description="Video resolution (best, worst, 360p, 720p, 1080p, etc.)")
):
    """
    Download video from the provided URL.
    
    Args:
        url: Video URL from supported platforms
        resolution: Desired video resolution (best, worst, 360p, 720p, 1080p, etc.)
    
    Returns:
        StreamingResponse with video file
    """
    temp_file = None
    temp_dir = None
    
    try:
        # Create a temporary directory for this download
        temp_dir = tempfile.mkdtemp()
        
        # Configure yt-dlp options
        ydl_opts = {
            'quiet': True,
            'no_warnings': True,
        }
        
        # Set format based on resolution
        if resolution == "best":
            ydl_opts['format'] = 'best'
        elif resolution == "worst":
            ydl_opts['format'] = 'worst'
        elif resolution.endswith('p'):
            # Try to get specific resolution
            height = resolution.replace('p', '')
            try:
                height_int = int(height)
                ydl_opts['format'] = f'best[height<={height_int}]'
            except ValueError:
                ydl_opts['format'] = 'best'
        else:
            ydl_opts['format'] = 'best'
        
        # First, get video info to determine filename
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            title = info.get('title', 'video')
            ext = info.get('ext', 'mp4')
            
            # Sanitize filename
            filename = sanitize_filename(f"{title}.{ext}")
            
            # Set output template to save in temp directory
            ydl_opts['outtmpl'] = os.path.join(temp_dir, '%(title)s.%(ext)s')
        
        # Track downloaded file
        downloaded_file = None
        
        def progress_hook(d):
            nonlocal downloaded_file
            if d['status'] == 'finished':
                downloaded_file = d.get('filename')
        
        ydl_opts['progress_hooks'] = [progress_hook]
        
        # Download video
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])
        
        # Find the downloaded file
        if downloaded_file and os.path.exists(downloaded_file):
            temp_file = downloaded_file
        else:
            # Fallback: find any video file in temp directory
            files = os.listdir(temp_dir)
            video_extensions = ['.mp4', '.webm', '.mkv', '.flv', '.avi', '.mov']
            for file in files:
                file_path = os.path.join(temp_dir, file)
                if os.path.isfile(file_path):
                    _, file_ext = os.path.splitext(file)
                    if file_ext.lower() in video_extensions:
                        temp_file = file_path
                        # Update filename with actual extension
                        _, actual_ext = os.path.splitext(file)
                        filename = sanitize_filename(f"{title}{actual_ext}")
                        break
        
        if not temp_file or not os.path.exists(temp_file):
            raise HTTPException(status_code=500, detail="Failed to download video")
        
        # Determine media type based on extension
        _, file_ext = os.path.splitext(temp_file)
        media_type_map = {
            '.mp4': 'video/mp4',
            '.webm': 'video/webm',
            '.mkv': 'video/x-matroska',
            '.flv': 'video/x-flv',
            '.avi': 'video/x-msvideo',
            '.mov': 'video/quicktime',
        }
        media_type = media_type_map.get(file_ext.lower(), 'video/mp4')
        
        # Stream the file
        def iterfile():
            with open(temp_file, mode="rb") as file:
                yield from file
            # Clean up temp file and directory after streaming
            try:
                if temp_file and os.path.exists(temp_file):
                    os.remove(temp_file)
                if temp_dir and os.path.exists(temp_dir):
                    os.rmdir(temp_dir)
            except:
                pass
        
        return StreamingResponse(
            iterfile(),
            media_type=media_type,
            headers={
                "Content-Disposition": f'attachment; filename="{filename}"',
                "Content-Type": media_type
            }
        )
        
    except yt_dlp.utils.DownloadError as e:
        # Clean up on error
        if temp_file and os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except:
                pass
        if temp_dir and os.path.exists(temp_dir):
            try:
                shutil.rmtree(temp_dir)
            except:
                pass
        raise HTTPException(status_code=400, detail=f"Download error: {str(e)}")
    except Exception as e:
        # Clean up on error
        if temp_file and os.path.exists(temp_file):
            try:
                os.remove(temp_file)
            except:
                pass
        if temp_dir and os.path.exists(temp_dir):
            try:
                shutil.rmtree(temp_dir)
            except:
                pass
        raise HTTPException(status_code=500, detail=f"Server error: {str(e)}")


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

