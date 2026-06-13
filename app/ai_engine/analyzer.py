
import json
import traceback
from app.utils.logger import logger
from app.ai_engine.prompt_builder import build_prompt
from app.ai_engine.gemini_client import call_gemini_with_retry
from app.ai_engine.scoring_engine import rank_all_roles


def validate_and_clamp(raw: dict, pre_scored_roles: list[dict]) -> dict:
    """Validate and clamp Gemini's response, ensure exactly 3 valid roles"""
    required_keys = [
        "candidate_summary", "domain", "seniority_level", "strongest_skills",
        "recommended_roles", "strengths", "improvement_areas", "career_path_suggestion"
    ]
    defaults = {
        "candidate_summary": "Summary unavailable",
        "domain": "General",
        "seniority_level": "Unknown",
        "strongest_skills": [],
        "recommended_roles": [],
        "strengths": [],
        "improvement_areas": [],
        "career_path_suggestion": ""
    }
    
    # Fill missing keys
    validated = {**defaults, **raw}
    
    # Validate and clamp seniority
    valid_seniorities = ["Fresher", "Junior", "Mid-level", "Senior"]
    if validated["seniority_level"] not in valid_seniorities:
        validated["seniority_level"] = "Mid-level"
    
    # Process recommended roles
    final_roles = []
    pre_scored_map = {r["role"]: r for r in pre_scored_roles}
    
    for role in validated.get("recommended_roles", []):
        role_name = role.get("role")
        if role_name in pre_scored_map:
            pre_score = pre_scored_map[role_name]["composite_score"]
            gemini_score = role.get("suitability_score", pre_score)
            # Clamp to ±15
            clamped_score = max(0, min(100, max(pre_score - 15, min(gemini_score, pre_score + 15))))
            final_roles.append({
                **role,
                "suitability_score": int(clamped_score)
            })
            if len(final_roles) >= 3:
                break
    
    # If we don't have 3 roles, take top from pre_scored
    for i in range(len(final_roles), 3):
        if i < len(pre_scored_roles):
            next_role = pre_scored_roles[i]
            final_roles.append({
                "role": next_role["role"],
                "suitability_score": int(next_role["composite_score"]),
                "reason": "Strong match based on skills and experience",
                "tech_stack_alignment": ", ".join(next_role["matched_skills"][:5]),
                "career_suitability": "Excellent fit for current skillset"
            })
    
    validated["recommended_roles"] = final_roles
    return validated


def enrich_with_breakdown(analysis: dict, pre_scored_roles: list[dict]) -> dict:
    """Attach score breakdown, matched/missing skills from scoring engine"""
    pre_scored_map = {r["role"]: r for r in pre_scored_roles}
    enriched_roles = []
    
    for role in analysis["recommended_roles"]:
        role_name = role["role"]
        if role_name in pre_scored_map:
            role_data = pre_scored_map[role_name]
            enriched_roles.append({
                **role,
                "score_breakdown": role_data["breakdown"],
                "matched_skills": role_data["matched_skills"],
                "missing_skills": role_data["missing_skills"]
            })
        else:
            enriched_roles.append(role)
    
    analysis["recommended_roles"] = enriched_roles
    return analysis


def analyze_candidate(parsed: dict) -> dict:
    """Two-layer analysis pipeline: scoring engine first, then Gemini refinement"""
    pre_scored = rank_all_roles(parsed)
    prompt = build_prompt(parsed, pre_scored)
    raw = call_gemini_with_retry(prompt)
    validated = validate_and_clamp(raw, pre_scored)
    return enrich_with_breakdown(validated, pre_scored)


def format_for_db(analysis: dict) -> dict:
    """Converts analysis dict to DB-ready format"""
    recommended_roles = analysis.get("recommended_roles", [])
    return {
        "candidate_summary": analysis.get("candidate_summary", "Summary unavailable"),
        "domain": analysis.get("domain", "General"),
        "seniority_level": analysis.get("seniority_level", "Unknown"),
        "strongest_skills": json.dumps(analysis.get("strongest_skills", [])),
        "recommended_roles": json.dumps(recommended_roles),
        "suitability_scores": json.dumps({}),
        "strengths": json.dumps(analysis.get("strengths", [])),
        "improvement_areas": json.dumps(analysis.get("improvement_areas", []))
    }


def safe_analyze_candidate(parsed: dict) -> dict:
    """Wraps analyze_candidate in try/except, uses mock scoring-only fallback on failure (never returns None)"""
    try:
        return analyze_candidate(parsed)
    except Exception as e:
        logger.error(f"Analysis error: {e}")
        logger.error(traceback.format_exc())
        # Fallback to scoring-only analysis
        try:
            pre_scored = rank_all_roles(parsed)
            # Use top 3 roles from scoring engine only
            fallback_roles = []
            for role in pre_scored[:3]:
                fallback_roles.append({
                    "role": role["role"],
                    "suitability_score": int(role["composite_score"]),
                    "reason": "Strong match based on skills and experience",
                    "tech_stack_alignment": ", ".join(role["matched_skills"][:5]),
                    "career_suitability": "Excellent fit for current skillset",
                    "score_breakdown": role["breakdown"],
                    "matched_skills": role["matched_skills"],
                    "missing_skills": role["missing_skills"]
                })
            
            # Build minimal fallback analysis
            tech_skills = parsed.get("skills", {}).get("technical", [])[:5]
            fallback = {
                "candidate_summary": f"Professional with experience in {', '.join(tech_skills[:3])}",
                "domain": "General",
                "seniority_level": "Mid-level",
                "strongest_skills": tech_skills[:3],
                "recommended_roles": fallback_roles,
                "strengths": tech_skills[:3],
                "improvement_areas": ["Cloud technologies", "Advanced frameworks"],
                "career_path_suggestion": "Focus on strengthening core skills and expanding domain knowledge"
            }
            return fallback
        except Exception as fallback_e:
            logger.error(f"Fallback also failed: {fallback_e}")
            # Ultimate fallback: just return an empty but valid structure
            return {
                "candidate_summary": "Candidate profile analyzed",
                "domain": "General",
                "seniority_level": "Unknown",
                "strongest_skills": [],
                "recommended_roles": [],
                "strengths": [],
                "improvement_areas": [],
                "career_path_suggestion": ""
            }
