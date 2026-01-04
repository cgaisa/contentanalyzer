"""
Autonomous Input Handler

Reads sources from config file and fetches latest URLs.
Supports YouTube channels, X/Twitter accounts, and RSS feeds.
Deduplicates via hash and skips already processed URLs.
"""

import json
import hashlib
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Set
import feedparser
import requests


def load_sources_config(config_path: Path = None) -> Dict:
    """
    Load sources configuration from JSON file.
    
    Args:
        config_path: Path to config file (default: ./config/sources.json)
        
    Returns:
        Dictionary containing sources configuration
    """
    if config_path is None:
        config_path = Path(__file__).parent.parent / "config" / "sources.json"
    
    if not config_path.exists():
        return {
            "youtube_channels": [],
            "twitter_accounts": [],
            "rss_feeds": []
        }
    
    with open(config_path, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_processed_urls(processed_dir: Path = None) -> Set[str]:
    """
    Load set of already processed URLs from hash file.
    
    Args:
        processed_dir: Directory containing processed URLs (default: ./inputs)
        
    Returns:
        Set of URL hashes (as strings)
    """
    if processed_dir is None:
        processed_dir = Path(__file__).parent
    
    hash_file = processed_dir / "processed_urls.json"
    
    if not hash_file.exists():
        return set()
    
    with open(hash_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
        return set(data.get("hashes", []))


def save_processed_url(url: str, processed_dir: Path = None) -> None:
    """
    Save URL hash to processed URLs file.
    
    Args:
        url: URL to mark as processed
        processed_dir: Directory to save processed URLs
    """
    if processed_dir is None:
        processed_dir = Path(__file__).parent
    
    processed_dir.mkdir(parents=True, exist_ok=True)
    hash_file = processed_dir / "processed_urls.json"
    
    url_hash = hashlib.md5(url.encode('utf-8')).hexdigest()
    processed = get_processed_urls(processed_dir)
    processed.add(url_hash)
    
    with open(hash_file, 'w', encoding='utf-8') as f:
        json.dump({"hashes": list(processed)}, f, indent=2)


def url_hash(url: str) -> str:
    """
    Generate hash for URL.
    
    Args:
        url: URL string
        
    Returns:
        MD5 hash of URL
    """
    return hashlib.md5(url.encode('utf-8')).hexdigest()


def fetch_youtube_channel_videos(channel_id: str, max_results: int = 10) -> List[Dict]:
    """
    Fetch latest videos from YouTube channel.
    Note: Requires YouTube Data API key in config.
    
    Args:
        channel_id: YouTube channel ID
        max_results: Maximum number of videos to fetch
        
    Returns:
        List of video URL dictionaries
    """
    # This is a placeholder - in production, use YouTube Data API v3
    # For now, return empty list as we don't have API key
    return []


def fetch_twitter_account_tweets(username: str, max_results: int = 10) -> List[Dict]:
    """
    Fetch latest tweets from Twitter/X account.
    Note: Requires Twitter API credentials in config.
    
    Args:
        username: Twitter/X username
        max_results: Maximum number of tweets to fetch
        
    Returns:
        List of tweet URL dictionaries
    """
    # This is a placeholder - in production, use Twitter API v2
    # For now, return empty list as we don't have API credentials
    return []


def fetch_rss_feed_items(feed_url: str, max_results: int = 10) -> List[Dict]:
    """
    Fetch latest items from RSS feed.
    
    Args:
        feed_url: RSS feed URL
        max_results: Maximum number of items to fetch
        
    Returns:
        List of item URL dictionaries
    """
    try:
        feed = feedparser.parse(feed_url)
        items = []
        
        for entry in feed.entries[:max_results]:
            link = entry.get('link', '')
            if link:
                items.append({
                    "url": link,
                    "title": entry.get('title', ''),
                    "published": entry.get('published', ''),
                    "content_type": "research"  # Default for RSS
                })
        
        return items
    except Exception as e:
        print(f"Error fetching RSS feed {feed_url}: {e}")
        return []


def discover_autonomous_inputs(
    config_path: Path = None,
    max_per_source: int = 10
) -> List[Dict]:
    """
    Discover new URLs from all configured sources.
    
    Args:
        config_path: Path to sources config file
        max_per_source: Maximum URLs per source type
        
    Returns:
        List of input dictionaries
    """
    sources = load_sources_config(config_path)
    processed = get_processed_urls()
    new_inputs = []
    
    # Process RSS feeds
    for feed_url in sources.get("rss_feeds", []):
        items = fetch_rss_feed_items(feed_url, max_per_source)
        for item in items:
            url = item["url"]
            if url_hash(url) not in processed:
                input_data = {
                    "url": url,
                    "content_type": item.get("content_type", "research"),
                    "source_tag": f"rss:{feed_url}",
                    "timestamp": datetime.utcnow().isoformat(),
                    "input_type": "autonomous",
                    "title": item.get("title", ""),
                    "published": item.get("published", "")
                }
                new_inputs.append(input_data)
                save_processed_url(url)
    
    # Process YouTube channels (placeholder - requires API)
    for channel_id in sources.get("youtube_channels", []):
        videos = fetch_youtube_channel_videos(channel_id, max_per_source)
        for video in videos:
            url = video.get("url", "")
            if url and url_hash(url) not in processed:
                input_data = {
                    "url": url,
                    "content_type": "youtube",
                    "source_tag": f"youtube:{channel_id}",
                    "timestamp": datetime.utcnow().isoformat(),
                    "input_type": "autonomous"
                }
                new_inputs.append(input_data)
                save_processed_url(url)
    
    # Process Twitter accounts (placeholder - requires API)
    for username in sources.get("twitter_accounts", []):
        tweets = fetch_twitter_account_tweets(username, max_per_source)
        for tweet in tweets:
            url = tweet.get("url", "")
            if url and url_hash(url) not in processed:
                input_data = {
                    "url": url,
                    "content_type": "social",
                    "source_tag": f"twitter:{username}",
                    "timestamp": datetime.utcnow().isoformat(),
                    "input_type": "autonomous"
                }
                new_inputs.append(input_data)
                save_processed_url(url)
    
    return new_inputs


def save_autonomous_inputs(inputs: List[Dict], output_dir: Path = None) -> List[Path]:
    """
    Save autonomous inputs to JSON files.
    
    Args:
        inputs: List of input dictionaries
        output_dir: Directory to save input files
        
    Returns:
        List of saved file paths
    """
    if output_dir is None:
        output_dir = Path(__file__).parent
    
    output_dir.mkdir(parents=True, exist_ok=True)
    saved_paths = []
    
    for input_data in inputs:
        url_hash_val = abs(hash(input_data["url"])) % 100000
        timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
        filename = f"autonomous_input_{timestamp}_{url_hash_val}.json"
        filepath = output_dir / filename
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(input_data, f, indent=2, ensure_ascii=False)
        
        saved_paths.append(filepath)
        input_data["saved_path"] = str(filepath)
    
    return saved_paths




