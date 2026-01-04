"""
Judgment Engine

Uses LLM to evaluate content against scoring rubric.
Returns scores, insight notes, and confidence flag.
Strictly follows rubric without creativity or summarization.
"""

import json
from typing import Dict, Optional
from .scoring_rubric import format_rubric_for_llm, validate_score, RUBRIC


def create_judgment_prompt(content: Dict, rubric_text: str) -> str:
    """
    Create prompt for LLM judgment.
    
    Args:
        content: Content object (dict with content_text and metadata) or raw text string
        rubric_text: Formatted rubric text
        
    Returns:
        Complete prompt string
    """
    # Normalize input: handle both dict and string
    if isinstance(content, str):
        content_text = content
        content_type = "unknown"
        source_url = "unknown"
    elif isinstance(content, dict):
        content_text = content.get("content_text", "")
        content_type = content.get('content_type', 'unknown')
        source_url = content.get('source_url', 'unknown')
    else:
        # Fallback for unexpected types
        content_text = str(content)
        content_type = "unknown"
        source_url = "unknown"
    
    content_preview = content_text[:2000]  # Limit preview length
    
    prompt = f"""You are a content quality evaluator. Your task is to score content against a strict rubric.

{rubric_text}

CONTENT TO EVALUATE:
Content Type: {content_type}
Source URL: {source_url}

Content Preview (first 2000 characters):
{content_preview}

INSTRUCTIONS:
1. Score each criterion on a scale of 1-5 based strictly on the rubric definitions
2. Provide a brief insight note (1-2 sentences) for each score explaining your reasoning
3. Indicate your confidence level (high/medium/low) based on content completeness
4. DO NOT summarize the content
5. DO NOT be creative - follow the rubric exactly
6. Base scores on the content provided, not assumptions

Respond in JSON format:
{{
    "scores": {{
        "audience_level": <1-5>,
        "information_density": <1-5>,
        "novelty": <1-5>,
        "value_type": <1-5>,
        "source_credibility": <1-5>,
        "actionability": <1-5>
    }},
    "insights": {{
        "audience_level": "<brief explanation>",
        "information_density": "<brief explanation>",
        "novelty": "<brief explanation>",
        "value_type": "<brief explanation>",
        "source_credibility": "<brief explanation>",
        "actionability": "<brief explanation>"
    }},
    "confidence": "high|medium|low"
}}
"""
    return prompt


def call_llm_for_judgment(prompt: str, model: str = "gpt-4o-mini") -> Dict:
    """
    Call LLM API for judgment.
    
    Args:
        prompt: Judgment prompt
        model: LLM model to use (default: gpt-4o-mini for Responses API)
        
    Returns:
        Dictionary with scores, insights, and confidence
    """
    try:
        from openai import OpenAI
        
        # Load environment variables from .env file if available
        try:
            from dotenv import load_dotenv
            from pathlib import Path
            import os
            
            # Try multiple possible locations for .env file
            # 1. Project root (where judgment_engine.py is: judgment/ -> parent -> .env)
            env_path = Path(__file__).parent.parent / '.env'
            if not env_path.exists():
                # 2. Current working directory
                env_path = Path(os.getcwd()) / '.env'
            if not env_path.exists():
                # 3. Try from project root
                project_root = Path(__file__).parent.parent
                env_path = project_root / '.env'
            
            # Load .env if found
            if env_path.exists():
                load_dotenv(env_path, override=True)
            else:
                # Try loading from current directory as fallback
                load_dotenv(override=True)
        except ImportError:
            # python-dotenv not installed, skip .env loading
            pass
        
        # Get API key from environment (loaded from .env or system env)
        import os
        api_key = os.getenv("OPENAI_API_KEY")
        
        if not api_key:
            raise ValueError("OPENAI_API_KEY not found. Set it in .env file or environment variable.")
        
        # Use new Responses API client
        client = OpenAI(api_key=api_key)
        
        # Combine system and user messages into the prompt
        full_prompt = f"You are a precise content quality evaluator. Always respond with valid JSON only.\n\n{prompt}"
        
        # Ensure model is a string literal (not an object/dict)
        # Convert to string and validate it's one of the supported models
        if isinstance(model, str):
            model_str = model
        else:
            # If model is not a string, use default
            model_str = "gpt-4.1-mini"
        
        # Ensure we use a valid Responses API model
        if model_str not in ["gpt-4.1-mini", "gpt-4o-mini"]:
            model_str = "gpt-4.1-mini"
        
        # Use standard Chat Completions API (more reliable than Responses API)
        try:
            response = client.chat.completions.create(
                model=model_str,
                messages=[
                    {"role": "system", "content": "You are a precise content quality evaluator. Always respond with valid JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                response_format={"type": "json_object"}
            )
            
            # Extract content from Chat Completions response
            if hasattr(response, 'choices') and len(response.choices) > 0:
                result_text = response.choices[0].message.content
                if result_text:
                    result = json.loads(result_text)
                    return result
                else:
                    raise RuntimeError("Chat Completions API returned empty content")
            else:
                raise RuntimeError("Chat Completions API returned no choices")
                
        except AttributeError:
            # Fallback: Try Responses API if Chat Completions doesn't exist (unlikely)
            response = client.responses.create(
                model=model_str,
                input=[{
                    "role": "user",
                    "content": full_prompt
                }]
            )
        
        # Extract text from response (for Responses API fallback)
        # Option A (preferred): Use output_text if available
        if hasattr(response, 'output_text') and response.output_text:
            result_text = response.output_text
        # Option B (fallback): Extract from output blocks
        elif hasattr(response, 'output') and response.output:
            # Handle output as list or single item
            if isinstance(response.output, list) and len(response.output) > 0:
                # Extract text from first output block
                output_block = response.output[0]
                if isinstance(output_block, str):
                    result_text = output_block
                elif hasattr(output_block, 'content'):
                    result_text = output_block.content
                elif hasattr(output_block, 'text'):
                    result_text = output_block.text
                elif isinstance(output_block, dict):
                    result_text = output_block.get('content', output_block.get('text', str(output_block)))
                else:
                    result_text = str(output_block)
            elif isinstance(response.output, str):
                result_text = response.output
            else:
                result_text = str(response.output)
        elif hasattr(response, 'text'):
            result_text = response.text
        elif hasattr(response, 'content'):
            result_text = response.content
        else:
            # Fallback: convert response to string
            result_text = str(response)
        
        # Ensure result_text is a string (not list/bytes) before JSON parsing
        if isinstance(result_text, (bytes, bytearray)):
            result_text = result_text.decode('utf-8')
        elif not isinstance(result_text, str):
            result_text = str(result_text)
        
        # Check if result_text is empty or invalid
        if not result_text or not result_text.strip():
            raise RuntimeError("LLM returned empty response")
        
        # Try to extract JSON from the response
        # Sometimes the response might have markdown code blocks or extra text
        result_text = result_text.strip()
        
        # Remove markdown code blocks if present
        if result_text.startswith("```json"):
            result_text = result_text[7:]  # Remove ```json
        elif result_text.startswith("```"):
            result_text = result_text[3:]  # Remove ```
        if result_text.endswith("```"):
            result_text = result_text[:-3]  # Remove closing ```
        
        result_text = result_text.strip()
        
        # Parse JSON from the text response (LLM returns JSON string)
        try:
            result = json.loads(result_text)
        except json.JSONDecodeError as e:
            # If JSON parsing fails, try to extract JSON object from the text
            import re
            json_match = re.search(r'\{[^{}]*(?:\{[^{}]*\}[^{}]*)*\}', result_text, re.DOTALL)
            if json_match:
                try:
                    result = json.loads(json_match.group(0))
                except json.JSONDecodeError:
                    raise RuntimeError(f"Failed to parse JSON from LLM response. Response preview: {result_text[:200]}")
            else:
                raise RuntimeError(f"LLM response is not valid JSON. Response preview: {result_text[:200]}")
        
        return result
    except ImportError:
        raise ImportError("openai library not installed. Install with: pip install openai")
    except json.JSONDecodeError as e:
        raise RuntimeError(f"Error parsing JSON response from LLM: {e}")
    except Exception as e:
        raise RuntimeError(f"Error calling LLM: {e}")


def validate_judgment_result(result: Dict) -> bool:
    """
    Validate judgment result structure and scores.
    
    Args:
        result: Judgment result dictionary
        
    Returns:
        True if valid, False otherwise
    """
    required_keys = ["scores", "insights", "confidence"]
    
    if not all(key in result for key in required_keys):
        return False
    
    scores = result.get("scores", {})
    insights = result.get("insights", {})
    
    # Check all criteria are present
    for criterion in RUBRIC.keys():
        if criterion not in scores or criterion not in insights:
            return False
        
        # Validate score range
        if not validate_score(criterion, scores[criterion]):
            return False
    
    # Validate confidence
    if result.get("confidence") not in ["high", "medium", "low"]:
        return False
    
    return True


def judge_content(content: Dict, model: str = "gpt-4.1-mini") -> Dict:
    """
    Judge content quality using LLM against rubric.
    
    Args:
        content: Content object (dict with content_text and metadata) or raw text string
        model: LLM model to use
        
    Returns:
        Dictionary containing:
        - scores: Dict of criterion scores
        - insights: Dict of insight notes
        - confidence: Confidence level string
        - timestamp: ISO timestamp
    """
    from datetime import datetime
    
    rubric_text = format_rubric_for_llm()
    prompt = create_judgment_prompt(content, rubric_text)
    
    try:
        result = call_llm_for_judgment(prompt, model)
        
        if not validate_judgment_result(result):
            raise ValueError("Invalid judgment result structure")
        
        # Add timestamp
        result["timestamp"] = datetime.utcnow().isoformat()
        result["model_used"] = model
        
        return result
    except Exception as e:
        # Return error result
        return {
            "scores": {criterion: 0 for criterion in RUBRIC.keys()},
            "insights": {criterion: f"Error: {str(e)}" for criterion in RUBRIC.keys()},
            "confidence": "low",
            "error": str(e),
            "timestamp": datetime.utcnow().isoformat()
        }

