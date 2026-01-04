"""
Social Media Content Extractor

Fetches tweets and threads from X/Twitter.
Extracts metadata including author, engagement, and timestamp.
"""

import re
import requests
from typing import Dict, List, Optional


def extract_tweet_id(url: str) -> Optional[str]:
    """
    Extract tweet ID from Twitter/X URL.
    
    Args:
        url: Twitter/X URL
        
    Returns:
        Tweet ID or None if invalid
    """
    patterns = [
        r'twitter\.com/\w+/status/(\d+)',
        r'x\.com/\w+/status/(\d+)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url, re.IGNORECASE)
        if match:
            return match.group(1)
    
    return None


def extract_username(url: str) -> Optional[str]:
    """
    Extract username from Twitter/X URL.
    
    Args:
        url: Twitter/X URL
        
    Returns:
        Username or None if invalid
    """
    patterns = [
        r'(?:twitter\.com|x\.com)/(\w+)/status',
        r'(?:twitter\.com|x\.com)/(\w+)/?$'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url, re.IGNORECASE)
        if match:
            return match.group(1)
    
    return None


def fetch_tweet_content(tweet_id: str) -> Optional[Dict]:
    """
    Fetch tweet content and metadata using Playwright for JavaScript rendering.
    Similar to YouTube extraction - uses a library to reliably extract content.
    
    Args:
        tweet_id: Tweet ID
        
    Returns:
        Dictionary with tweet content and metadata, or None if unavailable
    """
    try:
        from playwright.sync_api import sync_playwright
        
        url = f"https://x.com/i/web/status/{tweet_id}"
        
        # Use sync_playwright context manager
        with sync_playwright() as p:
            # Launch browser (headless) with proper args
            browser = p.chromium.launch(
                headless=True,
                args=['--no-sandbox', '--disable-setuid-sandbox', '--disable-dev-shm-usage']
            )
            context = browser.new_context(
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                viewport={'width': 1920, 'height': 1080}
            )
            page = context.new_page()
            
            try:
                # Navigate to tweet page with longer timeout
                try:
                    page.goto(url, wait_until='networkidle', timeout=45000)
                    # Wait longer for JavaScript to render
                    page.wait_for_timeout(5000)
                except Exception:
                    # Try with domcontentloaded if networkidle fails
                    try:
                        page.goto(url, wait_until='domcontentloaded', timeout=30000)
                        page.wait_for_timeout(5000)
                    except Exception:
                        context.close()
                        browser.close()
                        return None
                
                # Check if we're blocked or redirected to login
                current_url = page.url.lower()
                page_content = page.content().lower()
                if 'login' in current_url or 'sign in' in page_content or 'this page doesn' in page_content:
                    context.close()
                    browser.close()
                    return None
                
                # Wait for tweet content to load - try multiple selectors
                tweet_text = None
                
                # Wait for any tweet-related element
                wait_selectors = [
                    '[data-testid="tweetText"]',
                    'article',
                    'div[data-testid="tweet"]',
                    '[role="article"]',
                    'div[lang]'
                ]
                
                for selector in wait_selectors:
                    try:
                        page.wait_for_selector(selector, timeout=10000, state='attached')
                        break
                    except Exception:
                        continue
                
                # Additional wait for content to render
                page.wait_for_timeout(3000)
                
                # Extract tweet text using multiple methods
                # Method 1: Try data-testid="tweetText" selector (most reliable)
                selectors = [
                    '[data-testid="tweetText"]',
                    'div[data-testid="tweetText"]',
                    'article div[data-testid="tweetText"]',
                    'article div[lang]',
                    '[role="article"] div[lang]',
                    'div[lang][dir="auto"]',
                    'article span[lang]'
                ]
                
                for selector in selectors:
                    try:
                        elements = page.query_selector_all(selector)
                        for element in elements:
                            text = element.inner_text().strip()
                            if text and len(text) > 10:
                                tweet_text = text
                                break
                        if tweet_text:
                            break
                    except Exception:
                        continue
                
                # Method 2: Try to get from meta tags (often works even if page is blocked)
                if not tweet_text:
                    try:
                        meta_desc = page.query_selector('meta[property="og:description"]')
                        if meta_desc:
                            tweet_text = meta_desc.get_attribute('content')
                            if tweet_text:
                                tweet_text = tweet_text.strip()
                    except Exception:
                        pass
                
                # Method 3: Try page title
                if not tweet_text:
                    try:
                        title = page.title()
                        if title and (' / X' in title or ' / Twitter' in title):
                            tweet_text = title.split(' / ')[0].strip()
                            if len(tweet_text) < 10:
                                tweet_text = None
                    except Exception:
                        pass
                
                # Clean up
                context.close()
                browser.close()
                
                if tweet_text and len(tweet_text) > 10:
                    return {
                        "text": tweet_text,
                        "engagement": {},
                        "created_at": None
                    }
            except Exception:
                try:
                    context.close()
                    browser.close()
                except Exception:
                    pass
                return None
        
        return None
        
    except ImportError:
        # Playwright not installed - fallback to simple scraping
        try:
            url = f"https://x.com/i/web/status/{tweet_id}"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(url, headers=headers, timeout=15)
            
            if response.status_code == 200:
                from bs4 import BeautifulSoup
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Try meta description
                meta_desc = soup.find('meta', {'property': 'og:description'})
                if meta_desc and meta_desc.get('content'):
                    tweet_text = meta_desc.get('content').strip()
                    if tweet_text and len(tweet_text) > 10:
                        return {
                            "text": tweet_text,
                            "engagement": {},
                            "created_at": None
                        }
        except:
            pass
        
        return None
    except Exception as e:
        # Any error during fetching
        print(f"Error fetching tweet content: {e}")
        return None


def detect_thread(tweet_id: str, username: str) -> List[str]:
    """
    Detect if tweet is part of a thread and fetch all thread tweets.
    Note: Requires Twitter API access.
    
    Args:
        tweet_id: Initial tweet ID
        username: Tweet author username
        
    Returns:
        List of tweet IDs in thread
    """
    # Placeholder - in production, use Twitter API to detect replies
    # For now, return single tweet ID
    return [tweet_id]


def extract_social_content(url: str) -> Dict:
    """
    Extract content and metadata from Twitter/X URL.
    
    Args:
        url: Twitter/X URL
        
    Returns:
        Unified content object with content_text, metadata, content_type, source_url
    """
    tweet_id = extract_tweet_id(url)
    username = extract_username(url)
    
    if not tweet_id:
        raise ValueError(f"Could not extract tweet ID from URL: {url}")
    
    # Try to fetch tweet content via API
    tweet_data = fetch_tweet_content(tweet_id)
    
    if tweet_data:
        content_text = tweet_data.get("text", "")
        thread_ids = detect_thread(tweet_id, username)
        
        # If thread detected, fetch all thread tweets
        if len(thread_ids) > 1:
            thread_texts = [content_text]
            for tid in thread_ids[1:]:
                thread_tweet = fetch_tweet_content(tid)
                if thread_tweet:
                    thread_texts.append(thread_tweet.get("text", ""))
            content_text = "\n\n".join(thread_texts)
        
        metadata = {
            "tweet_id": tweet_id,
            "author": username,
            "engagement": tweet_data.get("engagement", {}),
            "timestamp": tweet_data.get("created_at", ""),
            "is_thread": len(thread_ids) > 1,
            "thread_length": len(thread_ids),
            "extraction_failed": False  # Successfully extracted
        }
    else:
        # Fallback: Try to extract from page title or provide informative message
        # Twitter/X pages sometimes have tweet text in meta tags or title
        content_text = None
        try:
            page_url = f"https://x.com/{username}/status/{tweet_id}" if username else f"https://x.com/i/web/status/{tweet_id}"
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
            }
            response = requests.get(page_url, headers=headers, timeout=10)
            
            if response.status_code == 200:
                # Try to extract from page title (often contains tweet preview)
                try:
                    from bs4 import BeautifulSoup
                    soup = BeautifulSoup(response.text, 'html.parser')
                    title = soup.find('title')
                    if title:
                        title_text = title.get_text()
                        # Twitter titles often format as "Post text... / X"
                        if ' / X' in title_text or ' / Twitter' in title_text:
                            tweet_preview = title_text.split(' / ')[0].strip()
                            if tweet_preview and len(tweet_preview) > 10:
                                content_text = tweet_preview
                except:
                    pass
        
        except:
            pass
        
        # If fallback didn't get content, use error message
        if not content_text or len(content_text.strip()) < 10:
            content_text = f"Tweet from @{username or 'unknown'}\nURL: {url}\n\nNote: Full tweet content could not be extracted automatically. This may be a protected account or the tweet may require authentication to view."
            extraction_success = False
        else:
            # Fallback successfully extracted content from title
            extraction_success = True
        
        # Determine extraction_failed flag based on whether we got real content
        extraction_failed = not extraction_success
        
        metadata = {
            "tweet_id": tweet_id,
            "author": username,
            "engagement": {},
            "timestamp": None,
            "is_thread": False,
            "thread_length": 1,
            "extraction_failed": extraction_failed  # False if we got content, True if we didn't
        }
    
    result = {
        "content_text": content_text,
        "metadata": metadata,
        "content_type": "social",
        "source_url": url
    }
    
    return result


def extract_social(url: str) -> Dict:
    """
    Unified public interface for social content extraction.
    Alias for extract_social_content for interface consistency.
    
    Args:
        url: Twitter/X URL
        
    Returns:
        Unified content object with content_text, metadata, content_type, source_url
    """
    return extract_social_content(url)


__all__ = [
    'extract_tweet_id',
    'extract_username',
    'fetch_tweet_content',
    'detect_thread',
    'extract_social_content',
    'extract_social'
]

