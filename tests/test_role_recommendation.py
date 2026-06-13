
import pytest
from app.ai_engine.scoring_engine import (
    skill_match_score, domain_alignment_score, experience_alignment_score,
    seniority_alignment_score, detect_primary_domain, rank_all_roles
)
from app.ai_engine.role_knowledge_base import ROLE_KNOWLEDGE_BASE
from app.ai_engine.analyzer import validate_and_clamp, enrich_with_breakdown


def test_skill_match_all_required_present():
    role = ROLE_KNOWLEDGE_BASE["Python Developer"]
    score, matched, missing = skill_match_score(["Python", "FastAPI"], role)
    assert score >= 30  # At least one required skill hit
    assert "Python" in matched


def test_skill_match_no_skills():
    role = ROLE_KNOWLEDGE_BASE["Python Developer"]
    score, matched, missing = skill_match_score([], role)
    assert score == 0.0
    assert len(missing) > 0


def test_domain_detection_backend():
    domain = detect_primary_domain(["Python", "FastAPI", "Django", "SQL"])
    assert domain == "Backend Engineering"


def test_domain_detection_ml():
    domain = detect_primary_domain(["TensorFlow", "PyTorch", "Python", "Scikit-learn"])
    assert domain == "ML & AI"


def test_seniority_exact_match():
    role = ROLE_KNOWLEDGE_BASE["Python Developer"]
    score = seniority_alignment_score(4.0, role)  # Mid-level
    assert score == 100.0


def test_seniority_two_levels_off():
    # Create a test role with only fresher seniority
    test_role = {
        "seniority_range": ["Fresher"]
    }
    score = seniority_alignment_score(5.0, test_role)  # Mid-level vs Fresher is two off
    assert score == 20.0


def test_rank_all_roles_sorted():
    parsed = {
        "skills": {"technical": ["Python", "FastAPI", "Django"]},
        "experience": [],
        "total_experience_years": 2.0
    }
    ranked = rank_all_roles(parsed)
    assert len(ranked) <= 10
    for i in range(len(ranked) - 1):
        assert ranked[i]["composite_score"] >= ranked[i + 1]["composite_score"]


def test_rank_filters_irrelevant_roles():
    parsed = {
        "skills": {"technical": ["Python", "FastAPI"]},
        "experience": [],
        "total_experience_years": 2.0
    }
    ranked = rank_all_roles(parsed)
    role_names = [r["role"] for r in ranked]
    assert "Embedded Systems Engineer" not in role_names


def test_clamp_inflated_gemini_score():
    pre_scored = [{"role": "Python Developer", "composite_score": 70, "breakdown": {}}]
    raw = {
        "recommended_roles": [{"role": "Python Developer", "suitability_score": 99}],
        "candidate_summary": "", "domain": "", "seniority_level": "Mid-level",
        "strongest_skills": [], "strengths": [], "improvement_areas": [],
        "career_path_suggestion": ""
    }
    validated = validate_and_clamp(raw, pre_scored)
    assert validated["recommended_roles"][0]["suitability_score"] == 85  # 70+15


def test_enrich_attaches_breakdown():
    pre_scored = [
        {
            "role": "Python Developer",
            "composite_score": 80,
            "breakdown": {"skill_match": 85, "domain_alignment": 75},
            "matched_skills": ["Python", "FastAPI"],
            "missing_skills": ["Docker"]
        }
    ]
    analysis = {
        "recommended_roles": [{"role": "Python Developer", "suitability_score": 80}],
        "candidate_summary": "", "domain": "", "seniority_level": "Mid-level",
        "strongest_skills": [], "strengths": [], "improvement_areas": [],
        "career_path_suggestion": ""
    }
    enriched = enrich_with_breakdown(analysis, pre_scored)
    assert "score_breakdown" in enriched["recommended_roles"][0]
    assert "matched_skills" in enriched["recommended_roles"][0]


def test_python_developer_top_for_backend():
    parsed = {
        "skills": {"technical": ["Python", "FastAPI", "Django", "SQL"]},
        "experience": [{"role": "Backend Intern", "company_name": "Test Co", "duration": "6 months"}],
        "total_experience_years": 1.0
    }
    ranked = rank_all_roles(parsed)
    assert len(ranked) > 0
    top_role = ranked[0]["role"]
    assert top_role in ["Python Developer", "Backend Engineer"]
