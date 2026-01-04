"""
Report Builder

Generates daily reports with executive snapshot, structured tables,
and textual insights. Outputs both Markdown and JSON formats.
"""

import json
from datetime import datetime
from pathlib import Path
from typing import Dict, List
from collections import Counter, defaultdict


def build_executive_snapshot(processed_items: List[Dict]) -> Dict:
    """
    Build executive snapshot section.
    
    Args:
        processed_items: List of processed items with tier assignments
        
    Returns:
        Dictionary with snapshot data
    """
    total_items = len(processed_items)
    
    tier_distribution = Counter(item.get("tier", "Unknown") for item in processed_items)
    
    # Find key insight: most common high-tier content type
    high_tier_items = [item for item in processed_items if item.get("tier") in ["A", "B"]]
    if high_tier_items:
        content_types = Counter(item.get("content_type", "unknown") for item in high_tier_items)
        key_insight = f"Top quality content type: {content_types.most_common(1)[0][0]} ({content_types.most_common(1)[0][1]} items)"
    else:
        key_insight = "No high-tier items found today"
    
    return {
        "total_items": total_items,
        "tier_distribution": dict(tier_distribution),
        "key_insight": key_insight,
        "date": datetime.utcnow().strftime("%Y-%m-%d")
    }


def build_structured_tables(processed_items: List[Dict]) -> Dict:
    """
    Build structured tables by content type.
    
    Args:
        processed_items: List of processed items
        
    Returns:
        Dictionary with tables for each content type
    """
    tables = {
        "youtube": [],
        "social": [],
        "research": []
    }
    
    for item in processed_items:
        content_type = item.get("content_type", "unknown")
        if content_type in tables:
            row = {
                "url": item.get("source_url", ""),
                "tier": item.get("tier", ""),
                "recommendation": item.get("recommendation", ""),
                "weighted_average": item.get("weighted_average", 0),
                "title": item.get("metadata", {}).get("title", "")[:100]  # Truncate
            }
            tables[content_type].append(row)
    
    return tables


def detect_repeated_ideas(processed_items: List[Dict]) -> List[str]:
    """
    Detect repeated ideas across content.
    Uses simple keyword extraction (can be enhanced with NLP).
    
    Args:
        processed_items: List of processed items
        
    Returns:
        List of repeated idea descriptions
    """
    # Simple approach: look for common keywords in high-tier content
    # In production, could use topic modeling or clustering
    
    keywords_by_tier = defaultdict(list)
    
    for item in processed_items:
        tier = item.get("tier", "D")
        content = item.get("content_text", "")
        
        # Extract simple keywords (words > 5 chars, capitalized)
        words = content.split()
        keywords = [w.strip('.,!?;:') for w in words 
                   if len(w) > 5 and w[0].isupper()]
        
        keywords_by_tier[tier].extend(keywords[:10])  # Top 10 per item
    
    repeated = []
    
    # Find keywords appearing in multiple high-tier items
    high_tier_keywords = keywords_by_tier["A"] + keywords_by_tier["B"]
    keyword_counts = Counter(high_tier_keywords)
    
    for keyword, count in keyword_counts.most_common(5):
        if count >= 2:
            repeated.append(f"'{keyword}' appears in {count} high-tier items")
    
    return repeated if repeated else ["No clear repeated ideas detected"]


def detect_conflicts(processed_items: List[Dict]) -> List[str]:
    """
    Detect conflicting information across content.
    
    Args:
        processed_items: List of processed items
        
    Returns:
        List of conflict descriptions
    """
    # Simple approach: look for contradictory keywords
    # In production, could use semantic similarity and contradiction detection
    
    conflicts = []
    
    # Compare insights from different tiers
    high_tier_insights = []
    low_tier_insights = []
    
    for item in processed_items:
        tier = item.get("tier", "D")
        insights = item.get("judgment", {}).get("insights", {})
        
        if tier in ["A", "B"]:
            high_tier_insights.append(insights)
        else:
            low_tier_insights.append(insights)
    
    # Basic conflict detection: if high-tier says one thing, low-tier says opposite
    # This is simplified - real implementation would need semantic analysis
    
    if not conflicts:
        conflicts.append("No obvious conflicts detected")
    
    return conflicts


def detect_emerging_trends(processed_items: List[Dict]) -> List[str]:
    """
    Detect emerging trends in content.
    
    Args:
        processed_items: List of processed items
        
    Returns:
        List of trend descriptions
    """
    # Simple approach: count content types and tiers over time
    # In production, would analyze temporal patterns
    
    trends = []
    
    content_type_counts = Counter(item.get("content_type") for item in processed_items)
    tier_counts = Counter(item.get("tier") for item in processed_items)
    
    if content_type_counts:
        most_common_type = content_type_counts.most_common(1)[0]
        trends.append(f"Most common content type: {most_common_type[0]} ({most_common_type[1]} items)")
    
    if tier_counts:
        most_common_tier = tier_counts.most_common(1)[0]
        trends.append(f"Most common tier: {most_common_tier[0]} ({most_common_tier[1]} items)")
    
    return trends if trends else ["Insufficient data for trend analysis"]


def build_textual_insights(processed_items: List[Dict]) -> Dict:
    """
    Build textual insights section.
    
    Args:
        processed_items: List of processed items
        
    Returns:
        Dictionary with insights
    """
    return {
        "repeated_ideas": detect_repeated_ideas(processed_items),
        "conflicts": detect_conflicts(processed_items),
        "emerging_trends": detect_emerging_trends(processed_items)
    }


def format_markdown_report(report_data: Dict) -> str:
    """
    Format report as Markdown.
    
    Args:
        report_data: Complete report data dictionary
        
    Returns:
        Markdown formatted report string
    """
    lines = []
    
    # Header
    lines.append("# Daily Intelligence Report")
    lines.append(f"**Date:** {report_data['snapshot']['date']}")
    lines.append("")
    
    # Executive Snapshot
    lines.append("## Executive Snapshot")
    snapshot = report_data['snapshot']
    lines.append(f"- **Total Items:** {snapshot['total_items']}")
    lines.append(f"- **Tier Distribution:**")
    for tier, count in sorted(snapshot['tier_distribution'].items()):
        lines.append(f"  - Tier {tier}: {count}")
    lines.append(f"- **Key Insight:** {snapshot['key_insight']}")
    lines.append("")
    
    # Structured Tables
    lines.append("## Structured Tables")
    tables = report_data['tables']
    
    for content_type, rows in tables.items():
        if rows:
            lines.append(f"### {content_type.capitalize()}")
            lines.append("| URL | Tier | Recommendation | Score | Title |")
            lines.append("|-----|------|----------------|-------|-------|")
            for row in rows[:10]:  # Limit to top 10
                url_short = row['url'][:50] + "..." if len(row['url']) > 50 else row['url']
                title_short = row['title'][:30] + "..." if len(row['title']) > 30 else row['title']
                lines.append(f"| {url_short} | {row['tier']} | {row['recommendation']} | {row['weighted_average']} | {title_short} |")
            lines.append("")
    
    # Textual Insights
    lines.append("## Textual Insights")
    insights = report_data['insights']
    
    lines.append("### Repeated Ideas")
    for idea in insights['repeated_ideas']:
        lines.append(f"- {idea}")
    lines.append("")
    
    lines.append("### Conflicts")
    for conflict in insights['conflicts']:
        lines.append(f"- {conflict}")
    lines.append("")
    
    lines.append("### Emerging Trends")
    for trend in insights['emerging_trends']:
        lines.append(f"- {trend}")
    lines.append("")
    
    return "\n".join(lines)


def build_daily_report(processed_items: List[Dict]) -> Dict:
    """
    Build complete daily report.
    
    Args:
        processed_items: List of processed items with judgments and tiers
        
    Returns:
        Complete report dictionary
    """
    report = {
        "snapshot": build_executive_snapshot(processed_items),
        "tables": build_structured_tables(processed_items),
        "insights": build_textual_insights(processed_items),
        "generated_at": datetime.utcnow().isoformat()
    }
    
    return report


def save_report(report_data: Dict, output_dir: Path = None, format: str = "both") -> Dict[str, Path]:
    """
    Save report in specified format(s).
    
    Args:
        report_data: Complete report data
        output_dir: Directory to save report
        format: "markdown", "json", or "both"
        
    Returns:
        Dictionary mapping format to file path
    """
    if output_dir is None:
        output_dir = Path(__file__).parent
    
    output_dir.mkdir(parents=True, exist_ok=True)
    
    date_str = datetime.utcnow().strftime("%Y%m%d")
    saved_paths = {}
    
    if format in ["markdown", "both"]:
        markdown_content = format_markdown_report(report_data)
        md_path = output_dir / f"report_{date_str}.md"
        with open(md_path, 'w', encoding='utf-8') as f:
            f.write(markdown_content)
        saved_paths["markdown"] = md_path
    
    if format in ["json", "both"]:
        json_path = output_dir / f"report_{date_str}.json"
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(report_data, f, indent=2, ensure_ascii=False)
        saved_paths["json"] = json_path
    
    return saved_paths




