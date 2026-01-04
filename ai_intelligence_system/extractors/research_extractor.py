"""
Research Content Extractor

Parses PDF and arXiv papers.
Extracts abstract, introduction, method, and conclusion sections.
"""

import re
from typing import Dict, List, Optional
from pathlib import Path
import requests
from urllib.parse import urlparse


def is_arxiv_url(url: str) -> bool:
    """
    Check if URL is an arXiv paper.
    
    Args:
        url: URL to check
        
    Returns:
        True if arXiv URL, False otherwise
    """
    return 'arxiv.org' in url.lower()


def extract_arxiv_id(url: str) -> Optional[str]:
    """
    Extract arXiv paper ID from URL.
    
    Args:
        url: arXiv URL
        
    Returns:
        arXiv ID or None if invalid
    """
    patterns = [
        r'arxiv\.org/(?:abs|pdf)/(\d+\.\d+)',
        r'arxiv\.org/(?:abs|pdf)/([a-z-]+/\d+\.\d+)'
    ]
    
    for pattern in patterns:
        match = re.search(pattern, url, re.IGNORECASE)
        if match:
            return match.group(1)
    
    return None


def fetch_arxiv_content(arxiv_id: str) -> Dict:
    """
    Fetch content from arXiv paper.
    
    Args:
        arxiv_id: arXiv paper ID
        
    Returns:
        Dictionary with paper content sections
    """
    try:
        import arxiv
        
        search = arxiv.Search(id_list=[arxiv_id])
        paper = next(search.results())
        
        # Extract sections using simple heuristics
        full_text = paper.summary  # Abstract is in summary
        
        # Try to get full text if available
        # Note: arxiv library doesn't provide full text, would need PDF parsing
        content = {
            "abstract": paper.summary,
            "introduction": "",
            "method": "",
            "conclusion": "",
            "title": paper.title,
            "authors": [author.name for author in paper.authors],
            "venue": "arXiv",
            "publication_date": paper.published.strftime("%Y-%m-%d") if paper.published else None
        }
        
        return content
    except ImportError:
        print("arxiv library not installed. Install with: pip install arxiv")
        return {
            "abstract": "",
            "introduction": "",
            "method": "",
            "conclusion": "",
            "title": "",
            "authors": [],
            "venue": "arXiv",
            "publication_date": None
        }
    except Exception as e:
        print(f"Error fetching arXiv paper {arxiv_id}: {e}")
        return {
            "abstract": "",
            "introduction": "",
            "method": "",
            "conclusion": "",
            "title": "",
            "authors": [],
            "venue": "arXiv",
            "publication_date": None
        }


def parse_pdf_sections(pdf_path: Path) -> Dict:
    """
    Parse PDF file and extract sections.
    
    Args:
        pdf_path: Path to PDF file
        
    Returns:
        Dictionary with extracted sections
    """
    try:
        import PyPDF2
        
        with open(pdf_path, 'rb') as file:
            pdf_reader = PyPDF2.PdfReader(file)
            full_text = ""
            
            for page in pdf_reader.pages:
                full_text += page.extract_text() + "\n"
        
        # Simple section extraction using keywords
        abstract = extract_section(full_text, ["abstract", "summary"])
        introduction = extract_section(full_text, ["introduction", "background"])
        method = extract_section(full_text, ["method", "methodology", "approach"])
        conclusion = extract_section(full_text, ["conclusion", "discussion", "summary"])
        
        return {
            "abstract": abstract,
            "introduction": introduction,
            "method": method,
            "conclusion": conclusion,
            "full_text": full_text
        }
    except ImportError:
        print("PyPDF2 not installed. Install with: pip install PyPDF2")
        return {
            "abstract": "",
            "introduction": "",
            "method": "",
            "conclusion": "",
            "full_text": ""
        }
    except Exception as e:
        print(f"Error parsing PDF {pdf_path}: {e}")
        return {
            "abstract": "",
            "introduction": "",
            "method": "",
            "conclusion": "",
            "full_text": ""
        }


def extract_section(text: str, keywords: List[str]) -> str:
    """
    Extract section from text using keywords.
    
    Args:
        text: Full text
        keywords: List of section keywords to search for
        
    Returns:
        Extracted section text
    """
    text_lower = text.lower()
    
    for keyword in keywords:
        pattern = rf'\b{re.escape(keyword)}\b'
        match = re.search(pattern, text_lower)
        if match:
            start = match.start()
            # Find next section or end of text
            next_section_pattern = r'\n\s*(?:abstract|introduction|method|conclusion|references|acknowledgment)'
            next_match = re.search(next_section_pattern, text_lower[start:], re.IGNORECASE)
            
            if next_match:
                end = start + next_match.start()
            else:
                end = len(text)
            
            return text[start:end].strip()
    
    return ""


def download_pdf(url: str, output_dir: Path = None) -> Optional[Path]:
    """
    Download PDF from URL.
    
    Args:
        url: PDF URL
        output_dir: Directory to save PDF
        
    Returns:
        Path to downloaded PDF or None if failed
    """
    if output_dir is None:
        output_dir = Path(__file__).parent.parent.parent / "temp"
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        filename = url.split('/')[-1] or "paper.pdf"
        if not filename.endswith('.pdf'):
            filename += '.pdf'
        
        filepath = output_dir / filename
        
        with open(filepath, 'wb') as f:
            f.write(response.content)
        
        return filepath
    except Exception as e:
        print(f"Error downloading PDF from {url}: {e}")
        return None


def _extract_html_research(url: str) -> Dict:
    """
    Extract content from HTML-based research articles (blogs/research pages).
    Private helper function for HTML extraction.
    
    Args:
        url: HTML page URL
        
    Returns:
        Dictionary with content_text and metadata, or None if extraction fails
    """
    try:
        from bs4 import BeautifulSoup
        
        # Fetch the HTML page
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=30)
        response.raise_for_status()
        
        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove unwanted elements
        for element in soup(['script', 'style', 'nav', 'footer', 'header', 'aside', 'iframe']):
            element.decompose()
        
        # Extract title
        title = ""
        if soup.title:
            title = soup.title.get_text().strip()
        elif soup.find('h1'):
            title = soup.find('h1').get_text().strip()
        
        # Extract main content
        content_text = ""
        
        # Try to find main content containers (in order of preference)
        content_selectors = [
            'article',
            'main',
            '[role="main"]',
            '.content',
            '.post-content',
            '.article-content',
            '.research-content'
        ]
        
        main_content = None
        for selector in content_selectors:
            main_content = soup.select_one(selector)
            if main_content:
                break
        
        # If no main container found, try div with class containing 'content' or 'article'
        if not main_content:
            for div in soup.find_all('div', class_=re.compile(r'content|article|post|research', re.I)):
                if len(div.get_text()) > 500:  # Reasonable content length
                    main_content = div
                    break
        
        # Extract text from main content or fallback to all paragraphs
        if main_content:
            # Get all paragraphs and headings from main content
            text_elements = main_content.find_all(['p', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li'])
            content_parts = []
            for elem in text_elements:
                text = elem.get_text().strip()
                if text and len(text) > 20:  # Filter very short fragments
                    content_parts.append(text)
            content_text = "\n\n".join(content_parts)
        else:
            # Fallback: extract all paragraphs
            paragraphs = soup.find_all('p')
            content_parts = []
            for p in paragraphs:
                text = p.get_text().strip()
                if text and len(text) > 20:
                    content_parts.append(text)
            content_text = "\n\n".join(content_parts)
        
        # Clean and limit text
        if content_text:
            # Collapse whitespace
            content_text = re.sub(r'\s+', ' ', content_text)
            content_text = re.sub(r'\n\s*\n', '\n\n', content_text)
            content_text = content_text.strip()
            
            # Limit to reasonable length (8-10k chars)
            max_length = 10000
            if len(content_text) > max_length:
                content_text = content_text[:max_length] + "... [truncated]"
        
        # Extract domain for venue
        parsed_url = urlparse(url)
        venue = parsed_url.netloc.replace('www.', '')
        
        # Best-effort author extraction (look for common patterns)
        authors = []
        # Try to find author meta tags or common author patterns
        author_meta = soup.find('meta', {'name': re.compile(r'author', re.I)})
        if author_meta and author_meta.get('content'):
            authors = [author_meta.get('content').strip()]
        
        metadata = {
            "authors": authors,
            "venue": venue,
            "publication_date": None,
            "title": title,
            "source": "html"
        }
        
        if not content_text or len(content_text) < 100:
            # Content too short, consider it failed
            return None
        
        return {
            "content_text": content_text,
            "metadata": metadata
        }
        
    except ImportError:
        # BeautifulSoup not installed
        return None
    except Exception as e:
        # Any other error during HTML extraction
        print(f"Error extracting HTML content from {url}: {e}")
        return None


def extract_research_content(url: str) -> Dict:
    """
    Extract content and metadata from research paper URL.
    Supports arXiv papers, PDF files, and HTML research pages.
    
    Args:
        url: Research paper URL (arXiv, PDF, or HTML research page)
        
    Returns:
        Unified content object with content_text, metadata, content_type, source_url
    """
    if is_arxiv_url(url):
        arxiv_id = extract_arxiv_id(url)
        if arxiv_id:
            paper_data = fetch_arxiv_content(arxiv_id)
            
            # Combine sections into content_text
            sections = []
            if paper_data.get("abstract"):
                sections.append(f"Abstract: {paper_data['abstract']}")
            if paper_data.get("introduction"):
                sections.append(f"Introduction: {paper_data['introduction']}")
            if paper_data.get("method"):
                sections.append(f"Method: {paper_data['method']}")
            if paper_data.get("conclusion"):
                sections.append(f"Conclusion: {paper_data['conclusion']}")
            
            content_text = "\n\n".join(sections) if sections else paper_data.get("abstract", "")
            
            metadata = {
                "authors": paper_data.get("authors", []),
                "venue": paper_data.get("venue", "arXiv"),
                "publication_date": paper_data.get("publication_date"),
                "title": paper_data.get("title", ""),
                "arxiv_id": arxiv_id
            }
        else:
            raise ValueError(f"Could not extract arXiv ID from URL: {url}")
    else:
        # Not arXiv - check if PDF or HTML
        url_lower = url.lower()
        
        if url_lower.endswith('.pdf') or '.pdf' in url_lower:
            # PDF URL - try PDF extraction
            pdf_path = download_pdf(url)
            
            if pdf_path and pdf_path.exists():
                paper_data = parse_pdf_sections(pdf_path)
                content_text = "\n\n".join([
                    paper_data.get("abstract", ""),
                    paper_data.get("introduction", ""),
                    paper_data.get("method", ""),
                    paper_data.get("conclusion", "")
                ]).strip()
                
                metadata = {
                    "authors": [],
                    "venue": None,
                    "publication_date": None,
                    "title": "",
                    "source": "pdf"
                }
            else:
                # PDF download failed - fallback
                content_text = f"[PDF content unavailable - download failed]\nURL: {url}"
                metadata = {
                    "authors": [],
                    "venue": None,
                    "publication_date": None,
                    "title": "",
                    "source": "url",
                    "extraction_failed": True
                }
        else:
            # HTML research page - try HTML extraction
            html_result = _extract_html_research(url)
            
            if html_result:
                content_text = html_result["content_text"]
                metadata = html_result["metadata"]
            else:
                # HTML extraction failed - fallback
                content_text = f"[HTML content extraction failed]\nURL: {url}\n\nThis may be a research article page, but content could not be extracted automatically."
                parsed_url = urlparse(url)
                venue = parsed_url.netloc.replace('www.', '')
                metadata = {
                    "authors": [],
                    "venue": venue,
                    "publication_date": None,
                    "title": "",
                    "source": "html",
                    "extraction_failed": True
                }
    
    result = {
        "content_text": content_text,
        "metadata": metadata,
        "content_type": "research",
        "source_url": url
    }
    
    return result


def extract_research(url: str) -> Dict:
    """
    Unified public interface for research content extraction.
    Alias for extract_research_content for interface consistency.
    
    Args:
        url: Research paper URL (PDF or arXiv)
        
    Returns:
        Unified content object with content_text, metadata, content_type, source_url
    """
    return extract_research_content(url)


__all__ = [
    'is_arxiv_url',
    'extract_arxiv_id',
    'fetch_arxiv_content',
    'parse_pdf_sections',
    'extract_section',
    'download_pdf',
    'extract_research_content',
    'extract_research'
]
