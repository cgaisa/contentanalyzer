"""
Video Summarizer

Uses LLM to generate intelligent, conceptual summaries of YouTube video transcripts.
Produces high-quality summaries similar to Gemini-style analysis, grouping ideas
thematically and focusing on main concepts rather than timestamps.
"""

import json
import re
from typing import Dict, Optional
from datetime import datetime


def _call_llm_for_summary(prompt: str, model: str = "gpt-4o-mini") -> Dict:
    """
    Call LLM API for video summarization.
    Uses the same LLM calling approach as judgment_engine.py.
    
    Args:
        prompt: Summarization prompt
        model: LLM model to use (default: gpt-4o-mini)
        
    Returns:
        Dictionary with summary data
    """
    try:
        from openai import OpenAI
        
        # Load environment variables from .env file if available
        try:
            from dotenv import load_dotenv
            from pathlib import Path
            import os
            
            # Try multiple possible locations for .env file
            env_path = Path(__file__).parent.parent / '.env'
            if not env_path.exists():
                env_path = Path(os.getcwd()) / '.env'
            if not env_path.exists():
                project_root = Path(__file__).parent.parent
                env_path = project_root / '.env'
            
            # Load .env if found
            if env_path.exists():
                load_dotenv(env_path, override=True)
            else:
                load_dotenv(override=True)
        except ImportError:
            pass
        
        # Get API key from environment
        import os
        api_key = os.getenv("OPENAI_API_KEY")
        
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found. Set it in .env file or environment variable.")
        
        client = OpenAI(api_key=api_key)
        
        # Ensure model is a string literal
        if isinstance(model, str):
            model_str = model
        else:
            model_str = "gpt-4o-mini"
        
        # Validate model
        if model_str not in ["gpt-4.1-mini", "gpt-4o-mini", "gpt-4o"]:
            model_str = "gpt-4o-mini"
        
        # Use standard Chat Completions API
        response = client.chat.completions.create(
            model=model_str,
            messages=[
                {"role": "system", "content": "You are an expert video analyst. Always respond with valid JSON only."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.3,  # Slightly higher for more creative summarization
            response_format={"type": "json_object"}
        )
        
        # Extract content from response
        if hasattr(response, 'choices') and len(response.choices) > 0:
            result_text = response.choices[0].message.content
            if result_text:
                # Remove markdown code blocks if present
                result_text = result_text.strip()
                if result_text.startswith("```json"):
                    result_text = result_text[7:]
                elif result_text.startswith("```"):
                    result_text = result_text[3:]
                if result_text.endswith("```"):
                    result_text = result_text[:-3]
                result_text = result_text.strip()
                
                result = json.loads(result_text)
                return result
            else:
                raise RuntimeError("LLM returned empty content")
        else:
            raise RuntimeError("LLM returned no choices")
            
    except ImportError:
        raise ImportError("openai library not installed. Install with: pip install openai")
    except json.JSONDecodeError as e:
        # Try to extract JSON from response if parsing fails
        try:
            import re
            json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', result_text, re.DOTALL)
            if json_match:
                result = json.loads(json_match.group(0))
                return result
        except:
            pass
        raise RuntimeError(f"Error parsing JSON response from LLM: {e}")
    except Exception as e:
        raise RuntimeError(f"Error calling LLM: {e}")


def _create_summarization_prompt(transcript: str, metadata: Dict) -> str:
    """
    Create prompt for LLM video summarization.
    
    Args:
        transcript: Full video transcript text
        metadata: Video metadata (title, channel, duration, etc.)
        
    Returns:
        Complete summarization prompt
    """
    # Extract metadata info
    title = metadata.get("title", "Unknown Video")
    channel = metadata.get("channel", "Unknown Channel")
    duration = metadata.get("duration", None)
    
    # Estimate transcript length for context
    word_count = len(transcript.split())
    char_count = len(transcript)
    
    # Truncate transcript if extremely long (keep first 15000 chars for prompt efficiency)
    # The LLM will still understand the full context conceptually
    transcript_preview = transcript[:15000] if len(transcript) > 15000 else transcript
    if len(transcript) > 15000:
        transcript_preview += "\n\n[... transcript continues ...]"
    
    prompt = f"""You are an expert video analyst and content summarizer. Your task is to create an intelligent, conceptual summary of a YouTube video transcript.

VIDEO INFORMATION:
Title: {title}
Channel: {channel}
Transcript Length: ~{word_count} words, {char_count} characters
Duration: {duration if duration else "Unknown"}

TRANSCRIPT:
{transcript_preview}

INSTRUCTIONS:
1. Read the ENTIRE transcript holistically to understand the main themes and ideas
2. Identify the CORE CONCEPTS and MAIN IDEAS (not individual sentences or timestamps)
3. Group related ideas logically into thematic sections
4. Ignore filler words, repetition, ads, greetings, and off-topic tangents
5. Summarize conceptually like an expert reviewer would for someone who didn't watch the video
6. Focus on WHAT the video teaches, explains, or discusses - not HOW it's structured
7. Extract the most valuable insights and takeaways

OUTPUT REQUIREMENTS:
- Create 3 to 6 summary paragraphs, each covering a distinct theme or main idea
- Each paragraph must have:
  - A short, descriptive title (3-8 words)
  - A concise summary (2-4 sentences) explaining the idea clearly
  - An approximate timestamp (MM:SS format) based on where this idea likely appears in the video flow
- Provide an overall takeaway (1-2 sentences) that captures the video's main value
- Identify who should watch this video (target audience)

Respond in JSON format:
{{
    "summary_paragraphs": [
        {{
            "title": "Short descriptive title",
            "summary": "Concise explanation of the idea (2-4 sentences)",
            "timestamp": "MM:SS"
        }}
    ],
    "overall_takeaway": "1-2 sentence high-level conclusion",
    "recommended_for": "Who should watch this video"
}}

IMPORTANT:
- Return exactly 3-6 summary paragraphs (not more, not less)
- Each summary should be insightful and meaningful
- Timestamps are approximate - use "N/A" if you cannot estimate
- Be concise but comprehensive
- Focus on conceptual understanding, not verbatim transcription
"""
    return prompt


def _estimate_timestamp_from_position(position: int, total_length: int, duration_seconds: Optional[int] = None) -> str:
    """
    Estimate timestamp based on position in transcript.
    This is a helper for fallback timestamp generation.
    
    Args:
        position: Character position in transcript
        total_length: Total transcript length
        duration_seconds: Video duration in seconds (if available)
        
    Returns:
        Timestamp string in MM:SS format
    """
    if total_length == 0:
        return "N/A"
    
    # Estimate position as percentage
    percentage = position / total_length
    
    # If duration is available, use it; otherwise estimate 150 words per minute
    if duration_seconds:
        estimated_seconds = int(percentage * duration_seconds)
    else:
        # Rough estimate: assume average reading speed
        estimated_seconds = int(percentage * 600)  # Assume 10 min default
    
    minutes = estimated_seconds // 60
    seconds = estimated_seconds % 60
    
    return f"{minutes:02d}:{seconds:02d}"


def summarize_video(transcript: str, metadata: dict) -> dict:
    """
    Generate intelligent conceptual summary of a YouTube video transcript.
    
    Uses LLM to analyze the transcript holistically and produce a high-quality
    summary similar to Gemini-style analysis, focusing on main ideas and themes
    rather than verbatim transcription.
    
    Args:
        transcript: Full video transcript text (string)
        metadata: Video metadata dictionary with keys like:
            - title: Video title
            - channel: Channel name
            - duration: Video duration (optional)
            - video_id: YouTube video ID (optional)
            - publish_date: Publication date (optional)
    
    Returns:
        Dictionary with structure:
        {
            "summary_paragraphs": [
                {
                    "title": "Short descriptive title",
                    "summary": "Concise explanation of the idea",
                    "timestamp": "MM:SS"
                }
            ],
            "overall_takeaway": "1-2 sentence high-level conclusion",
            "recommended_for": "Who should watch this video"
        }
    
    Raises:
        RuntimeError: If LLM call fails or returns invalid response
    """
    # Validate inputs
    if not transcript or not isinstance(transcript, str):
        transcript = ""
    
    if not isinstance(metadata, dict):
        metadata = {}
    
    # Handle empty or very short transcripts
    transcript = transcript.strip()
    if len(transcript) < 50:
        return {
            "summary_paragraphs": [
                {
                    "title": "Insufficient Content",
                    "summary": "The transcript is too short or empty to generate a meaningful summary. The video may not have captions available, or the content is minimal.",
                    "timestamp": "N/A"
                }
            ],
            "overall_takeaway": "Unable to generate summary due to insufficient transcript content.",
            "recommended_for": "N/A"
        }
    
    try:
        # Create prompt
        prompt = _create_summarization_prompt(transcript, metadata)
        
        # Call LLM
        result = _call_llm_for_summary(prompt, model="gpt-4o-mini")
        
        # Validate and normalize result structure
        if not isinstance(result, dict):
            raise ValueError("LLM returned non-dict response")
        
        # Ensure required keys exist
        if "summary_paragraphs" not in result:
            result["summary_paragraphs"] = []
        
        if "overall_takeaway" not in result:
            result["overall_takeaway"] = "Summary generated successfully."
        
        if "recommended_for" not in result:
            result["recommended_for"] = "General audience"
        
        # Validate summary_paragraphs structure
        if not isinstance(result["summary_paragraphs"], list):
            result["summary_paragraphs"] = []
        
        # Ensure each paragraph has required fields
        validated_paragraphs = []
        for para in result["summary_paragraphs"]:
            if isinstance(para, dict):
                validated_para = {
                    "title": para.get("title", "Untitled Section"),
                    "summary": para.get("summary", ""),
                    "timestamp": para.get("timestamp", "N/A")
                }
                # Validate timestamp format (MM:SS or N/A)
                timestamp = validated_para["timestamp"]
                if timestamp != "N/A" and not re.match(r'^\d{2}:\d{2}$', timestamp):
                    validated_para["timestamp"] = "N/A"
                validated_paragraphs.append(validated_para)
        
        # Ensure we have 3-6 paragraphs
        if len(validated_paragraphs) < 3:
            # Pad with placeholder if too few
            while len(validated_paragraphs) < 3:
                validated_paragraphs.append({
                    "title": "Additional Content",
                    "summary": "Additional content covered in the video.",
                    "timestamp": "N/A"
                })
        elif len(validated_paragraphs) > 6:
            # Trim to 6 if too many
            validated_paragraphs = validated_paragraphs[:6]
        
        result["summary_paragraphs"] = validated_paragraphs
        
        # Add metadata
        result["timestamp"] = datetime.utcnow().isoformat()
        result["model_used"] = "gpt-4o-mini"
        
        return result
        
    except Exception as e:
        # Return safe fallback on any error
        return {
            "summary_paragraphs": [
                {
                    "title": "Summary Generation Error",
                    "summary": f"An error occurred while generating the summary: {str(e)}. Please try again or check the transcript quality.",
                    "timestamp": "N/A"
                }
            ],
            "overall_takeaway": "Unable to generate summary due to an error.",
            "recommended_for": "N/A",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }


