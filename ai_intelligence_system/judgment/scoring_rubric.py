"""
Scoring Rubric Definition

Strict, human-editable rubric for content quality evaluation.
Each criterion includes definition, 1-5 scale, and score explanations.
"""


RUBRIC = {
    "audience_level": {
        "definition": "The technical sophistication required to understand the content",
        "scale": {
            1: "Layperson - No technical background needed",
            2: "General audience - Basic technical concepts explained",
            3: "Intermediate - Assumes some domain knowledge",
            4: "Advanced - Requires significant expertise",
            5: "Expert - Assumes deep specialized knowledge"
        }
    },
    "information_density": {
        "definition": "Amount of substantive information per unit of content",
        "scale": {
            1: "Very low - Mostly filler, minimal substance",
            2: "Low - Some useful information, but diluted",
            3: "Moderate - Balanced information density",
            4: "High - Dense with valuable information",
            5: "Very high - Extremely information-rich, every sentence counts"
        }
    },
    "novelty": {
        "definition": "How new, unique, or original the information or perspective is",
        "scale": {
            1: "Completely derivative - Nothing new, rehashed content",
            2: "Mostly derivative - Minor variations on known ideas",
            3: "Some novelty - New angle or combination of ideas",
            4: "Significant novelty - Genuinely new insights or findings",
            5: "Highly novel - Breakthrough or paradigm-shifting content"
        }
    },
    "value_type": {
        "definition": "The type of value the content provides",
        "scale": {
            1: "Entertainment only - No practical or intellectual value",
            2: "Minimal value - Slight entertainment or basic information",
            3: "Educational - Teaches concepts or skills",
            4: "Actionable - Provides actionable insights or frameworks",
            5: "Transformative - Changes understanding or enables significant action"
        }
    },
    "source_credibility": {
        "definition": "Trustworthiness and authority of the source",
        "scale": {
            1: "Low credibility - Unknown or unreliable source",
            2: "Questionable - Source has mixed reputation",
            3: "Moderate - Established source with some credibility",
            4: "High - Well-regarded expert or institution",
            5: "Very high - Recognized authority or peer-reviewed"
        }
    },
    "actionability": {
        "definition": "How directly applicable or implementable the content is",
        "scale": {
            1: "Not actionable - Purely theoretical or abstract",
            2: "Minimally actionable - Vague or high-level guidance",
            3: "Somewhat actionable - General principles or frameworks",
            4: "Highly actionable - Clear steps or specific guidance",
            5: "Immediately actionable - Ready-to-use tools, code, or procedures"
        }
    }
}


def get_rubric() -> dict:
    """
    Get the complete scoring rubric.
    
    Returns:
        Dictionary containing all rubric criteria
    """
    return RUBRIC


def get_criterion_definition(criterion: str) -> dict:
    """
    Get definition and scale for a specific criterion.
    
    Args:
        criterion: Criterion name
        
    Returns:
        Dictionary with definition and scale
    """
    return RUBRIC.get(criterion, {})


def format_rubric_for_llm() -> str:
    """
    Format rubric as text for LLM prompt.
    
    Returns:
        Formatted string containing rubric instructions
    """
    lines = ["CONTENT QUALITY SCORING RUBRIC", "=" * 50, ""]
    
    for criterion, data in RUBRIC.items():
        lines.append(f"{criterion.upper().replace('_', ' ')}")
        lines.append(f"Definition: {data['definition']}")
        lines.append("Scoring Scale:")
        for score, description in data['scale'].items():
            lines.append(f"  {score}: {description}")
        lines.append("")
    
    return "\n".join(lines)


def validate_score(criterion: str, score: int) -> bool:
    """
    Validate that a score is within valid range for a criterion.
    
    Args:
        criterion: Criterion name
        score: Score value
        
    Returns:
        True if valid, False otherwise
    """
    if criterion not in RUBRIC:
        return False
    
    return 1 <= score <= 5




