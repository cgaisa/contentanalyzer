"""
Feedback Logger

Stores user decisions on processed content.
Records: decision, timestamp, and content context.
No retraining, no embeddings.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional


def log_feedback(
    content_url: str,
    decision: str,
    content_context: Optional[Dict] = None,
    feedback_file: Path = None
) -> Dict:
    """
    Log user feedback for a content item.
    
    Args:
        content_url: URL of the content
        decision: User decision (important, save, ignore, repeated)
        content_context: Optional context about the content
        feedback_file: Path to feedback log file
        
    Returns:
        Dictionary containing logged feedback entry
    """
    valid_decisions = ["important", "save", "ignore", "repeated"]
    
    if decision.lower() not in valid_decisions:
        raise ValueError(
            f"Invalid decision: {decision}. "
            f"Must be one of: {', '.join(valid_decisions)}"
        )
    
    if feedback_file is None:
        feedback_file = Path(__file__).parent / "feedback_log.json"
    
    feedback_file.parent.mkdir(parents=True, exist_ok=True)
    
    feedback_entry = {
        "url": content_url,
        "decision": decision.lower(),
        "timestamp": datetime.utcnow().isoformat(),
        "content_context": content_context or {}
    }
    
    # Load existing feedback
    existing_feedback = load_feedback(feedback_file)
    existing_feedback.append(feedback_entry)
    
    # Save updated feedback
    with open(feedback_file, 'w', encoding='utf-8') as f:
        json.dump(existing_feedback, f, indent=2, ensure_ascii=False)
    
    return feedback_entry


def load_feedback(feedback_file: Path = None) -> List[Dict]:
    """
    Load all feedback entries.
    
    Args:
        feedback_file: Path to feedback log file
        
    Returns:
        List of feedback entries
    """
    if feedback_file is None:
        feedback_file = Path(__file__).parent / "feedback_log.json"
    
    if not feedback_file.exists():
        return []
    
    with open(feedback_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def get_feedback_for_url(url: str, feedback_file: Path = None) -> Optional[Dict]:
    """
    Get feedback entry for a specific URL.
    
    Args:
        url: Content URL
        feedback_file: Path to feedback log file
        
    Returns:
        Feedback entry or None if not found
    """
    all_feedback = load_feedback(feedback_file)
    
    for entry in all_feedback:
        if entry.get("url") == url:
            return entry
    
    return None


def get_feedback_by_decision(decision: str, feedback_file: Path = None) -> List[Dict]:
    """
    Get all feedback entries with a specific decision.
    
    Args:
        decision: Decision type to filter by
        feedback_file: Path to feedback log file
        
    Returns:
        List of feedback entries matching decision
    """
    all_feedback = load_feedback(feedback_file)
    
    return [entry for entry in all_feedback if entry.get("decision") == decision.lower()]


def get_recent_feedback(days: int = 7, feedback_file: Path = None) -> List[Dict]:
    """
    Get feedback entries from the last N days.
    
    Args:
        days: Number of days to look back
        feedback_file: Path to feedback log file
        
    Returns:
        List of recent feedback entries
    """
    from datetime import timedelta
    
    all_feedback = load_feedback(feedback_file)
    cutoff_date = datetime.utcnow() - timedelta(days=days)
    
    recent = []
    for entry in all_feedback:
        entry_time = datetime.fromisoformat(entry.get("timestamp", ""))
        if entry_time >= cutoff_date:
            recent.append(entry)
    
    return recent




