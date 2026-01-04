# AI Intelligence System

A complete internal, notebook-first AI Intelligence System for content quality evaluation. This system processes content from multiple sources, evaluates quality using a strict rubric, and generates daily intelligence reports.

## System Overview

The system consists of ONE pipeline serving TWO inputs:
1. **Manual Input** (user-provided URLs)
2. **Autonomous Daily Discovery** (from configured sources)

Both inputs feed into the same pipeline:
```
Input → Extraction → Judgment → Tier Mapping → Report → Feedback → Preference Memory
```

## Project Structure

```
ai_intelligence_system/
├── inputs/              # Input layer (manual and autonomous)
├── extractors/          # Content extraction (YouTube, Social, Research)
├── judgment/            # Quality judgment and tier mapping
├── reports/             # Daily report generation
├── memory/              # Feedback logging and preference memory
├── scheduler/           # (Reserved for future scheduling)
├── config/              # Configuration files
├── notebooks/           # Jupyter notebooks
├── requirements.txt     # Python dependencies
└── README.md            # This file
```

## Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd ai_intelligence_system
   ```

2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables:**
   ```bash
   export OPENAI_API_KEY="your-api-key-here"
   ```

   On Windows:
   ```powershell
   $env:OPENAI_API_KEY="your-api-key-here"
   ```

## Configuration

### Sources Configuration

Edit `config/sources.json` to configure autonomous discovery sources:

```json
{
  "youtube_channels": ["channel_id_1", "channel_id_2"],
  "twitter_accounts": ["username1", "username2"],
  "rss_feeds": ["https://example.com/feed.xml"]
}
```

**Note:** YouTube and Twitter require API credentials. RSS feeds work without authentication.

### System Configuration

Edit `config/config.json` to adjust system settings:

```json
{
  "llm": {
    "model": "gpt-4",
    "temperature": 0.1,
    "api_key_env": "OPENAI_API_KEY"
  },
  "preferences": {
    "short_term_days": 14,
    "long_term_days": 90,
    "learning_enabled": true
  }
}
```

## Usage

### Notebook-First Approach

The main entry point is the Jupyter notebook:

```bash
jupyter notebook notebooks/main_pipeline.ipynb
```

The notebook demonstrates:
- Manual input processing
- Autonomous daily discovery
- Full pipeline execution
- Report generation
- Feedback logging
- Preference memory management

### Manual Input

```python
from inputs.manual_input import process_manual_input

input_data = process_manual_input(
    url="https://www.youtube.com/watch?v=example",
    content_type="youtube",
    source_tag="manual_test"
)
```

### Autonomous Discovery

```python
from inputs.autonomous_input import discover_autonomous_inputs, save_autonomous_inputs

# Discover new content
inputs = discover_autonomous_inputs(max_per_source=10)

# Save discovered inputs
save_autonomous_inputs(inputs)
```

### Content Extraction

```python
from extractors.youtube_extractor import extract_youtube_content
from extractors.social_extractor import extract_social_content
from extractors.research_extractor import extract_research_content

# Extract YouTube content
youtube_content = extract_youtube_content("https://www.youtube.com/watch?v=example")

# Extract Social content
social_content = extract_social_content("https://twitter.com/user/status/123")

# Extract Research content
research_content = extract_research_content("https://arxiv.org/abs/1234.5678")
```

### Quality Judgment

```python
from judgment.judgment_engine import judge_content
from judgment.tier_mapper import map_judgment_to_tier

# Judge content
judgment = judge_content(content)

# Map to tier
tier_result = map_judgment_to_tier(judgment)
print(f"Tier: {tier_result['tier']}")
print(f"Recommendation: {tier_result['recommendation']}")
```

### Report Generation

```python
from reports.report_builder import build_daily_report, save_report

# Build report from processed items
report = build_daily_report(processed_items)

# Save report (Markdown and JSON)
saved_paths = save_report(report, format="both")
```

### Feedback Logging

```python
from memory.feedback_logger import log_feedback

# Log user decision
log_feedback(
    content_url="https://example.com",
    decision="important",  # or "save", "ignore", "repeated"
    content_context={"tier": "A", "content_type": "research"}
)
```

### Preference Memory

```python
from memory.preference_memory import (
    update_short_term_memory,
    update_long_term_baseline,
    reset_preferences,
    freeze_learning
)

# Update preferences from feedback
update_short_term_memory()
update_long_term_baseline()

# Manage learning
freeze_learning()  # Disable preference updates
reset_preferences()  # Reset all preferences
```

## Scoring Rubric

The system uses a strict 6-criterion rubric:

1. **Audience Level** (1-5): Technical sophistication required
2. **Information Density** (1-5): Amount of substantive information
3. **Novelty** (1-5): How new or original the content is
4. **Value Type** (1-5): Type of value provided
5. **Source Credibility** (1-5): Trustworthiness of source
6. **Actionability** (1-5): How directly applicable the content is

Each criterion is scored 1-5 with detailed definitions. See `judgment/scoring_rubric.py` for complete rubric.

## Tier Mapping

Content is mapped to tiers based on weighted averages:

- **Tier A** (≥4.0): Excellent - Read/Watch
- **Tier B** (≥3.0): Good - Save
- **Tier C** (≥2.0): Average - Review Later
- **Tier D** (<2.0): Below Average - Ignore

## Daily Reports

Reports include:

1. **Executive Snapshot**: Total items, tier distribution, key insight
2. **Structured Tables**: Organized by content type (YouTube, Social, Research)
3. **Textual Insights**: Repeated ideas, conflicts, emerging trends

Reports are generated in both Markdown and JSON formats.

## Dependencies

- `requests`: HTTP requests
- `feedparser`: RSS feed parsing
- `openai`: LLM API access
- `youtube-transcript-api`: YouTube transcript extraction
- `arxiv`: arXiv paper access
- `PyPDF2`: PDF parsing

See `requirements.txt` for complete list.

## System Constraints

- **NO frontend, UI, or web frameworks**
- **NO authentication or dashboards**
- **NO APIs or web services**
- **NO ML training or fine-tuning**
- **NO embeddings by default**
- **NO LangChain or agent frameworks**
- **NO async unless explicitly needed**

This is a **Python-only, notebook-first, modular system** focused on content quality evaluation.

## Notes

- YouTube and Twitter extraction require API credentials (not included)
- RSS feeds work without authentication
- LLM judgment requires OpenAI API key (set via environment variable)
- All modules are runnable independently
- System runs locally without GPU requirements

## License

Internal use only.




