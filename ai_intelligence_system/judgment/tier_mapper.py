"""
Tier Mapper

Rule-based tier mapping from judgment scores to A/B/C/D tiers.
Generates recommendations based on weighted averages.
"""

from typing import Dict, List
from .scoring_rubric import RUBRIC


# Weight configuration for tier calculation
CRITERION_WEIGHTS = {
    "audience_level": 0.10,
    "information_density": 0.20,
    "novelty": 0.25,
    "value_type": 0.20,
    "source_credibility": 0.15,
    "actionability": 0.10
}


TIER_THRESHOLDS = {
    "A": 4.0,  # Excellent
    "B": 3.0,  # Good
    "C": 2.0,  # Average
    "D": 1.0   # Below average
}


RECOMMENDATION_RULES = {
    "A": {
        "weighted_avg_min": 4.0,
        "min_criteria": {
            "novelty": 4,
            "value_type": 4
        },
        "recommendation": "Read / Watch"
    },
    "B": {
        "weighted_avg_min": 3.0,
        "min_criteria": {
            "value_type": 3
        },
        "recommendation": "Save"
    },
    "C": {
        "weighted_avg_min": 2.0,
        "recommendation": "Review Later"
    },
    "D": {
        "weighted_avg_min": 0.0,
        "recommendation": "Ignore"
    }
}


def calculate_weighted_average(scores: Dict[str, int]) -> float:
    """
    Calculate weighted average of scores.
    
    Args:
        scores: Dictionary of criterion scores
        
    Returns:
        Weighted average score
    """
    total_weight = 0.0
    weighted_sum = 0.0
    
    for criterion, score in scores.items():
        if criterion in CRITERION_WEIGHTS:
            weight = CRITERION_WEIGHTS[criterion]
            weighted_sum += score * weight
            total_weight += weight
    
    if total_weight == 0:
        return 0.0
    
    return weighted_sum / total_weight


def map_to_tier(scores: Dict[str, int]) -> str:
    """
    Map scores to tier (A, B, C, or D).
    
    Args:
        scores: Dictionary of criterion scores
        
    Returns:
        Tier letter (A, B, C, or D)
    """
    weighted_avg = calculate_weighted_average(scores)
    
    # Check tier thresholds in descending order
    if weighted_avg >= TIER_THRESHOLDS["A"]:
        # Verify A-tier criteria
        if (scores.get("novelty", 0) >= 4 and 
            scores.get("value_type", 0) >= 4):
            return "A"
        # Downgrade to B if criteria not met
        return "B"
    elif weighted_avg >= TIER_THRESHOLDS["B"]:
        # Verify B-tier criteria
        if scores.get("value_type", 0) >= 3:
            return "B"
        # Downgrade to C if criteria not met
        return "C"
    elif weighted_avg >= TIER_THRESHOLDS["C"]:
        return "C"
    else:
        return "D"


def generate_recommendation(tier: str, scores: Dict[str, int]) -> str:
    """
    Generate recommendation based on tier and scores.
    
    Args:
        tier: Tier letter (A, B, C, or D)
        scores: Dictionary of criterion scores
        
    Returns:
        Recommendation string
    """
    rules = RECOMMENDATION_RULES.get(tier, RECOMMENDATION_RULES["D"])
    return rules["recommendation"]


def map_judgment_to_tier(judgment_result: Dict) -> Dict:
    """
    Map judgment result to tier and recommendation.
    
    Args:
        judgment_result: Judgment result with scores
        
    Returns:
        Dictionary containing:
        - tier: Tier letter (A, B, C, D)
        - weighted_average: Calculated weighted average
        - recommendation: Recommendation string
        - scores: Original scores
    """
    scores = judgment_result.get("scores", {})
    
    tier = map_to_tier(scores)
    weighted_avg = calculate_weighted_average(scores)
    recommendation = generate_recommendation(tier, scores)
    
    return {
        "tier": tier,
        "weighted_average": round(weighted_avg, 2),
        "recommendation": recommendation,
        "scores": scores,
        "weights_used": CRITERION_WEIGHTS
    }


def map_tier(judgment_result: Dict) -> Dict:
    """
    Map judgment result to tier and recommendation.
    Alias for map_judgment_to_tier for compatibility.
    
    Args:
        judgment_result: Judgment result with scores
        
    Returns:
        Dictionary containing:
        - tier: Tier letter (A, B, C, D)
        - weighted_average: Calculated weighted average
        - recommendation: Recommendation string
        - scores: Original scores
    """
    return map_judgment_to_tier(judgment_result)


__all__ = [
    'calculate_weighted_average',
    'map_to_tier',
    'generate_recommendation',
    'map_judgment_to_tier',
    'map_tier'
]

