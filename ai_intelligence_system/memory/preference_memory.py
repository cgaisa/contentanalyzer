"""
Preference Memory

Implements short-term memory (7-14 days) and long-term baseline.
Reweights future judgments based on user feedback.
Includes reset and freeze learning capabilities.
"""

import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Dict, List, Optional
from collections import defaultdict
from .feedback_logger import load_feedback


SHORT_TERM_DAYS = 14
LONG_TERM_DAYS = 90


def load_preference_memory(memory_file: Path = None) -> Dict:
    """
    Load preference memory from file.
    
    Args:
        memory_file: Path to memory file
        
    Returns:
        Dictionary containing preference memory
    """
    if memory_file is None:
        memory_file = Path(__file__).parent / "preference_memory.json"
    
    if not memory_file.exists():
        return {
            "short_term": {},
            "long_term_baseline": {},
            "learning_enabled": True,
            "last_updated": datetime.utcnow().isoformat()
        }
    
    with open(memory_file, 'r', encoding='utf-8') as f:
        return json.load(f)


def save_preference_memory(memory_data: Dict, memory_file: Path = None) -> None:
    """
    Save preference memory to file.
    
    Args:
        memory_data: Memory data dictionary
        memory_file: Path to memory file
    """
    if memory_file is None:
        memory_file = Path(__file__).parent / "preference_memory.json"
    
    memory_file.parent.mkdir(parents=True, exist_ok=True)
    memory_data["last_updated"] = datetime.utcnow().isoformat()
    
    with open(memory_file, 'w', encoding='utf-8') as f:
        json.dump(memory_data, f, indent=2, ensure_ascii=False)


def update_short_term_memory(feedback_file: Path = None, memory_file: Path = None) -> Dict:
    """
    Update short-term memory from recent feedback.
    
    Args:
        feedback_file: Path to feedback log
        memory_file: Path to memory file
        
    Returns:
        Updated short-term memory dictionary
    """
    from .feedback_logger import get_recent_feedback
    
    memory = load_preference_memory(memory_file)
    recent_feedback = get_recent_feedback(SHORT_TERM_DAYS, feedback_file)
    
    # Aggregate feedback by content characteristics
    short_term = defaultdict(lambda: {"positive": 0, "negative": 0, "total": 0})
    
    for entry in recent_feedback:
        decision = entry.get("decision", "")
        context = entry.get("content_context", {})
        
        # Extract relevant characteristics
        content_type = context.get("content_type", "unknown")
        tier = context.get("tier", "unknown")
        
        key = f"{content_type}_{tier}"
        
        if decision in ["important", "save"]:
            short_term[key]["positive"] += 1
        elif decision in ["ignore", "repeated"]:
            short_term[key]["negative"] += 1
        
        short_term[key]["total"] += 1
    
    memory["short_term"] = dict(short_term)
    save_preference_memory(memory, memory_file)
    
    return memory["short_term"]


def update_long_term_baseline(feedback_file: Path = None, memory_file: Path = None) -> Dict:
    """
    Update long-term baseline from all historical feedback.
    
    Args:
        feedback_file: Path to feedback log
        memory_file: Path to memory file
        
    Returns:
        Updated long-term baseline dictionary
    """
    all_feedback = load_feedback(feedback_file)
    
    memory = load_preference_memory(memory_file)
    
    # Aggregate all feedback
    baseline = defaultdict(lambda: {"positive": 0, "negative": 0, "total": 0})
    
    for entry in all_feedback:
        decision = entry.get("decision", "")
        context = entry.get("content_context", {})
        
        content_type = context.get("content_type", "unknown")
        tier = context.get("tier", "unknown")
        
        key = f"{content_type}_{tier}"
        
        if decision in ["important", "save"]:
            baseline[key]["positive"] += 1
        elif decision in ["ignore", "repeated"]:
            baseline[key]["negative"] += 1
        
        baseline[key]["total"] += 1
    
    memory["long_term_baseline"] = dict(baseline)
    save_preference_memory(memory, memory_file)
    
    return memory["long_term_baseline"]


def calculate_reweighting_factors(
    content_type: str,
    tier: str,
    memory_file: Path = None
) -> Dict[str, float]:
    """
    Calculate reweighting factors for judgment criteria based on preferences.
    
    Args:
        content_type: Type of content
        tier: Assigned tier
        memory_file: Path to memory file
        
    Returns:
        Dictionary mapping criterion names to weight multipliers
    """
    memory = load_preference_memory(memory_file)
    
    if not memory.get("learning_enabled", True):
        return {}  # No reweighting if learning disabled
    
    key = f"{content_type}_{tier}"
    
    short_term = memory.get("short_term", {}).get(key, {})
    baseline = memory.get("long_term_baseline", {}).get(key, {})
    
    factors = {}
    
    # Calculate preference ratio
    if short_term.get("total", 0) > 0:
        short_term_ratio = short_term.get("positive", 0) / short_term["total"]
    else:
        short_term_ratio = 0.5
    
    if baseline.get("total", 0) > 0:
        baseline_ratio = baseline.get("positive", 0) / baseline["total"]
    else:
        baseline_ratio = 0.5
    
    # If short-term preference differs significantly from baseline, apply reweighting
    if abs(short_term_ratio - baseline_ratio) > 0.2:
        # Boost criteria that align with preferences
        # This is simplified - real implementation would be more sophisticated
        if short_term_ratio > baseline_ratio:
            # User likes this type more recently
            factors["value_type"] = 1.1
            factors["actionability"] = 1.05
        else:
            # User likes this type less recently
            factors["value_type"] = 0.9
            factors["actionability"] = 0.95
    
    return factors


def reset_preferences(memory_file: Path = None) -> None:
    """
    Reset all preference memory.
    
    Args:
        memory_file: Path to memory file
    """
    memory = {
        "short_term": {},
        "long_term_baseline": {},
        "learning_enabled": True,
        "last_updated": datetime.utcnow().isoformat()
    }
    
    save_preference_memory(memory, memory_file)


def freeze_learning(memory_file: Path = None) -> None:
    """
    Freeze learning (disable preference updates).
    
    Args:
        memory_file: Path to memory file
    """
    memory = load_preference_memory(memory_file)
    memory["learning_enabled"] = False
    save_preference_memory(memory, memory_file)


def unfreeze_learning(memory_file: Path = None) -> None:
    """
    Unfreeze learning (enable preference updates).
    
    Args:
        memory_file: Path to memory file
    """
    memory = load_preference_memory(memory_file)
    memory["learning_enabled"] = True
    save_preference_memory(memory, memory_file)


def apply_noise_reduction(memory_data: Dict, min_samples: int = 5) -> Dict:
    """
    Apply noise reduction to memory data.
    Removes entries with insufficient samples.
    
    Args:
        memory_data: Memory data dictionary
        min_samples: Minimum number of samples required
        
    Returns:
        Filtered memory data
    """
    filtered = {}
    
    for key, value in memory_data.items():
        if isinstance(value, dict) and value.get("total", 0) >= min_samples:
            filtered[key] = value
    
    return filtered

