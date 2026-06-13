import pytest
import json
from unittest.mock import patch, MagicMock
from google.api_core.exceptions import ResourceExhausted
from app.ai_engine.prompt_builder import build_resume_prompt
from app.ai_engine.gemini_client import call_gemini, call_gemini_with_retry
from app.ai_engine.analyzer import safe_analyze_candidate, format_for_db, analyze_candidate

def test_build_prompt_contains_skills():
    """
    Assert that the constructed prompt contains the candidate's skill names.
    """
    parsed = {
        "full_name": "Test Candidate",
        "skills": {
            "technical": ["Python", "FastAPI"],
            "soft": ["Communication"],
            "languages": ["English"]
        }
    }
    prompt = build_resume_prompt(parsed)
    assert "Python" in prompt
    assert "FastAPI" in prompt
    assert "Communication" in prompt
    assert "English" in prompt


def test_build_prompt_requests_json_only():
    """
    Assert that the prompt instructions explicitly end with strict JSON only.
    """
    parsed = {"full_name": "Test Candidate"}
    prompt = build_resume_prompt(parsed)
    assert prompt.endswith("Respond with valid JSON only. No markdown. No explanation.")


@patch("google.generativeai.GenerativeModel")
def test_call_gemini_strips_markdown_fences(mock_model_class):
    """
    Assert call_gemini strips JSON markdown codeblock wrapper fences.
    """
    mock_response = MagicMock()
    # Mocking Gemini response with markdown wrappers
    mock_response.text = '```json\n{"candidate_summary": "Test Summary"}\n```'
    
    mock_model = MagicMock()
    mock_model.generate_content.return_value = mock_response
    mock_model_class.return_value = mock_model
    
    with patch("os.getenv", return_value="fake_api_key"):
        res = call_gemini("dummy prompt")
        assert res == {"candidate_summary": "Test Summary"}


@patch("google.generativeai.GenerativeModel")
def test_call_gemini_regex_fallback(mock_model_class):
    """
    Assert call_gemini extracts embedded JSON via regex when surrounded by extra text.
    """
    mock_response = MagicMock()
    # Mock response containing preamble/postamble and JSON
    mock_response.text = 'Here is the JSON you wanted:\n{"candidate_summary": "Regex Success"}\nHope this helps!'
    
    mock_model = MagicMock()
    mock_model.generate_content.return_value = mock_response
    mock_model_class.return_value = mock_model
    
    with patch("os.getenv", return_value="fake_api_key"):
        res = call_gemini("dummy prompt")
        assert res == {"candidate_summary": "Regex Success"}


@patch("app.ai_engine.gemini_client.call_gemini")
@patch("time.sleep")  # Speeds up backoff timing
def test_retry_on_resource_exhausted(mock_sleep, mock_call):
    """
    Assert call_gemini_with_retry retries on ResourceExhausted and eventually returns dict.
    """
    mock_call.side_effect = [
        ResourceExhausted("Rate limit hit"),
        ResourceExhausted("Rate limit hit"),
        {"domain": "Backend Engineering"}
    ]
    
    res = call_gemini_with_retry("dummy prompt")
    assert res == {"domain": "Backend Engineering"}
    assert mock_call.call_count == 3
    assert mock_sleep.call_count == 2


@patch("app.ai_engine.gemini_client.call_gemini")
@patch("time.sleep")
def test_no_retry_on_value_error(mock_sleep, mock_call):
    """
    Assert call_gemini_with_retry fails immediately without retrying on ValueError.
    """
    mock_call.side_effect = ValueError("JSON unparseable")
    
    with pytest.raises(ValueError):
        call_gemini_with_retry("dummy prompt")
        
    assert mock_call.call_count == 1
    assert mock_sleep.call_count == 0


@patch("app.ai_engine.analyzer.analyze_candidate")
def test_safe_analyze_returns_none_on_failure(mock_analyze):
    """
    Assert safe_analyze_candidate returns None gracefully on RuntimeError.
    """
    mock_analyze.side_effect = RuntimeError("All retries failed")
    parsed = {"email": "test@example.com"}
    
    res = safe_analyze_candidate(parsed)
    assert res is None


def test_format_for_db_serializes_roles():
    """
    Assert format_for_db formats output into JSON strings as expected by the DB.
    """
    analysis = {
        "candidate_summary": "Experienced engineer",
        "recommended_roles": [
            {"role": "Python Developer", "suitability_score": 90, "domain_alignment": "Perfect match", "tech_stack_alignment": "Python, FastAPI", "career_suitability": "Great fit"},
            {"role": "Backend Engineer", "suitability_score": 85, "domain_alignment": "Good match", "tech_stack_alignment": "Python", "career_suitability": "Matches experience"}
        ],
        "strengths": ["FastAPI", "Python"]
    }
    
    formatted = format_for_db(analysis)
    
    assert formatted["candidate_summary"] == "Experienced engineer"
    
    # Assert JSON-serialized recommended roles (keeps the full structure)
    roles_list = json.loads(formatted["recommended_roles"])
    assert roles_list == analysis["recommended_roles"]
    
    # Assert JSON-serialized strengths list
    strengths_list = json.loads(formatted["strengths"])
    assert strengths_list == ["FastAPI", "Python"]
