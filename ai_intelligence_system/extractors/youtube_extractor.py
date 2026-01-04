"""
YouTube Content Extractor

Fetches transcript and metadata from YouTube videos.
Marks videos for fallback summarization if transcript is missing.
"""

import re
from typing import Dict, Optional
import requests
from urllib.parse import urlparse, parse_qs


def extract_video_id(url: str) -> Optional[str]:
    """
    Extract YouTube video ID from URL.
    
    Args:
        url: YouTube URL
        
    Returns:
        Video ID or None if invalid
    """
    patterns = [
        r'(?:youtube\.com\/watch\?v=|youtu\.be\/|youtube\.com\/embed\/)([^&\n?#]+)',
        r'youtube\.com\/watch\?.*v=([^&\n?#]+)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url)
        if match:
            return match.group(1)
    
    return None


def fetch_youtube_transcript(video_id: str) -> Optional[str]:
    """
    Fetch transcript from YouTube video.
    Uses youtube-transcript-api if available, otherwise returns None.
    
    Args:
        video_id: YouTube video ID
        
    Returns:
        Transcript text or None if unavailable
    """
    try:
        from youtube_transcript_api import YouTubeTranscriptApi
        # Use the correct API: fetch() method returns FetchedTranscript
        # We instantiate internally to provide get_transcript-like interface
        api = YouTubeTranscriptApi()
        fetched_transcript = api.fetch(video_id)
        # Extract text from transcript snippets (FetchedTranscript is iterable)
        transcript_text = ' '.join([snippet.text for snippet in fetched_transcript])
        return transcript_text
    except ImportError:
        print("youtube-transcript-api not installed. Install with: pip install youtube-transcript-api")
        return None
    except Exception as e:
        # Handle all transcript-related exceptions gracefully
        # (TranscriptsDisabled, NoTranscriptFound, VideoUnavailable, etc.)
        print(f"Error fetching transcript for video {video_id}: {e}")
        return None


def fetch_youtube_metadata(video_id: str) -> Dict:
    """
    Fetch metadata from YouTube video.
    Note: Requires YouTube Data API or web scraping.
    
    Args:
        video_id: YouTube video ID
        
    Returns:
        Dictionary containing metadata
    """
    # Placeholder - in production, use YouTube Data API v3
    # For now, return minimal metadata
    return {
        "duration": None,
        "channel": None,
        "publish_date": None,
        "title": None
    }


def extract_youtube_content(url: str) -> Dict:
    """
    Extract content and metadata from YouTube URL.
    
    Args:
        url: YouTube video URL
        
    Returns:
        Unified content object with content_text, metadata, content_type, source_url
    """
    video_id = extract_video_id(url)
    
    if not video_id:
        raise ValueError(f"Could not extract video ID from URL: {url}")
    
    transcript = fetch_youtube_transcript(video_id)
    metadata = fetch_youtube_metadata(video_id)
    
    # Mark for fallback if transcript is missing
    needs_fallback = transcript is None or len(transcript.strip()) == 0
    
    result = {
        "content_text": transcript if transcript else "",
        "metadata": {
            **metadata,
            "video_id": video_id,
            "needs_fallback": needs_fallback,
            "transcript_available": transcript is not None
        },
        "content_type": "youtube",
        "source_url": url
    }
    
    return result


def extract_youtube(url: str) -> Dict:
    """
    Extract content and metadata from YouTube URL.
    Alias for extract_youtube_content for compatibility.
    
    Args:
        url: YouTube video URL
        
    Returns:
        Unified content object with content_text, metadata, content_type, source_url
    """
    return extract_youtube_content(url)


__all__ = [
    'extract_video_id',
    'fetch_youtube_transcript',
    'fetch_youtube_metadata',
    'extract_youtube_content',
    'extract_youtube'
]

