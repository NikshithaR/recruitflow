import os
import re
import json
import time
from dotenv import load_dotenv
import google.generativeai as genai
from google.api_core.exceptions import ResourceExhausted, ServiceUnavailable
from app.utils.logger import logger

# Load environment variables
load_dotenv()

def call_gemini(prompt: str) -> dict:
    """
    Calls the Gemini API using gemini-1.5-flash and parses the structured JSON response.
    Strips markdown code fences and has regex fallback for unparseable output.
    """
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise ValueError("GEMINI_API_KEY not found in environment variables")
        
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel("gemini-2.0-flash")
    
    logger.info("Sending prompt to Gemini API...")
    response = model.generate_content(prompt)
    raw_text = response.text or ""
    
    # Strip markdown fences if present
    cleaned = raw_text.strip()
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:].strip()
    elif cleaned.startswith("```"):
        cleaned = cleaned[3:].strip()
        
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3].strip()
        
    # Attempt normal JSON parse
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        logger.warning("Standard JSON decoding failed. Attempting regex extraction fallback...")
        # Fallback to extracting the first {...} block using regex
        match = re.search(r'\{.*\}', cleaned, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except json.JSONDecodeError:
                pass
                
        raise ValueError(f"Gemini returned unparseable response: {raw_text[:200]}")

def call_gemini_with_retry(prompt: str, max_retries: int = 3) -> dict:
    """
    Calls call_gemini with exponential backoff on transient errors:
    ResourceExhausted, ServiceUnavailable, ConnectionError, and TimeoutError.
    Does not retry on ValueError.
    """
    retry_delay = 2  # Start with 2 seconds
    
    for attempt in range(max_retries + 1):
        try:
            return call_gemini(prompt)
        except (ResourceExhausted, ServiceUnavailable, ConnectionError, TimeoutError) as e:
            if attempt == max_retries:
                logger.error(f"Gemini API unavailable after {max_retries} retries. Raising RuntimeError.")
                raise RuntimeError("Gemini API unavailable after 3 retries")
            
            logger.warning(
                f"Gemini API transient failure ({type(e).__name__}): {e}. "
                f"Retrying in {retry_delay}s... (Attempt {attempt + 1}/{max_retries})"
            )
            time.sleep(retry_delay)
            retry_delay *= 2  # Exponential backoff (2s -> 4s -> 8s)
        except ValueError as e:
            # Format failure: fail immediately as it's a prompt/response parsing issue
            logger.error(f"Gemini formatting error: {e}")
            raise e
        except Exception as e:
            # Log and raise other unexpected exceptions immediately
            logger.error(f"Gemini unexpected exception ({type(e).__name__}): {e}")
            raise e
