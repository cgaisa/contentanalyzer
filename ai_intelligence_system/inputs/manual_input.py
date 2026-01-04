"""
Manual Input Handler

Accepts user-provided URLs with content type classification.
Validates URLs and stores input as JSON with timestamps.
"""

import json
import re
from datetime import datetime
from pathlib import Path
from typing import Dict, Optional


def validate_url(url: str) -> bool:
    """
    Validate URL format.
    
    Args:
        url: URL string to validate
        
    Returns:
        True if valid URL format, False otherwise
    """
    url_pattern = re.compile(
        r'^https?://'  # http:// or https://
        r'(?:(?:[A-Z0-9](?:[A-Z0-9-]{0,61}[A-Z0-9])?\.)+[A-Z]{2,6}\.?|'  # domain...
        r'localhost|'  # localhost...
        r'\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3})'  # ...or ip
        r'(?::\d+)?'  # optional port
        r'(?:/?|[/?]\S+)$', re.IGNORECASE)
    return url_pattern.match(url) is not None


def validate_content_type(content_type: str) -> bool:
    """
    Validate content type.
    
    Args:
        content_type: Content type string
        
    Returns:
        True if valid content type, False otherwise
    """
    valid_types = ['youtube', 'social', 'research']
    return content_type.lower() in valid_types


def create_manual_input(
    url: str,
    content_type: str,
    source_tag: Optional[str] = None,
    source: Optional[str] = None
) -> Dict:
    """
    Create a manual input entry.
    
    Args:
        url: URL to process
        content_type: Type of content (youtube | social | research)
        source_tag: Optional source identifier
        source: Optional source identifier (defaults to "manual" if None)
        
    Returns:
        Dictionary containing input data
        
    Raises:
        ValueError: If URL or content_type is invalid
    """
    if not validate_url(url):
        raise ValueError(f"Invalid URL format: {url}")
    
    if not validate_content_type(content_type):
        raise ValueError(
            f"Invalid content_type: {content_type}. "
            f"Must be one of: youtube, social, research"
        )
    
    # Set source to "manual" if None
    if source is None:
        source = "manual"
    
    input_data = {
        "url": url,
        "content_type": content_type.lower(),
        "source_tag": source_tag,
        "source": source,
        "timestamp": datetime.utcnow().isoformat(),
        "input_type": "manual"
    }
    
    return input_data


def save_manual_input(input_data: Dict, output_dir: Path = None) -> Path:
    """
    Save manual input to JSON file.
    
    Args:
        input_data: Input data dictionary
        output_dir: Directory to save input file (default: ./inputs)
        
    Returns:
        Path to saved file
    """
    if output_dir is None:
        output_dir = Path(__file__).parent
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    # Create filename from timestamp and URL hash
    url_hash = abs(hash(input_data["url"])) % 100000
    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"manual_input_{timestamp}_{url_hash}.json"
    filepath = output_dir / filename
    
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(input_data, f, indent=2, ensure_ascii=False)
    
    return filepath


def process_manual_input(
    url: str,
    content_type: str,
    source_tag: Optional[str] = None,
    save: bool = True,
    output_dir: Path = None
) -> Dict:
    """
    Process and optionally save a manual input.
    
    Args:
        url: URL to process
        content_type: Type of content (youtube | social | research)
        source_tag: Optional source identifier
        save: Whether to save to file
        output_dir: Directory to save input file
        
    Returns:
        Dictionary containing input data
    """
    input_data = create_manual_input(url, content_type, source_tag)
    
    if save:
        filepath = save_manual_input(input_data, output_dir)
        input_data["saved_path"] = str(filepath)
    
    return input_data


