
import json


def build_resume_prompt(parsed: dict) -> str:
    """Legacy function for backwards compatibility"""
    return build_prompt(parsed, [])


def build_prompt(parsed: dict, pre_scored_roles: list[dict]) -> str:
    """
    Constructs an optimized prompt (lower token count, precise instructions)
    """
    # Extract key fields only
    name = parsed.get("full_name") or "Unknown"
    tech_skills = parsed.get("skills", {}).get("technical", [])
    experience = parsed.get("experience", [])
    total_exp = parsed.get("total_experience_years")
    
    # Serialize compactly
    serialized_exp = "\n".join([
        f"- {exp.get('role', '')} at {exp.get('company_name', '')}: {exp.get('description', '')[:100]}"
        for exp in experience
    ])[:500]  # Keep experience under 500 chars to save tokens
    
    serialized_scored_roles = "\n".join([
        f"{r['role']} ({r['composite_score']}/100)"
        for r in pre_scored_roles
    ]) if pre_scored_roles else ""

    return f"""Recruitment AI: Recommend 3 roles from pre-scored list, adjust scores ±15 max.
Candidate: {name}, {total_exp} years exp
Tech Skills: {', '.join(tech_skills[:15])}  # Limit to 15 skills for brevity
Experience:
{serialized_exp}

Pre-scored Roles (adjust ±15 max):
{serialized_scored_roles}

Return valid JSON only (no markdown):
{{
  "candidate_summary": "40-60 words",
  "domain": "primary domain",
  "seniority_level": "Fresher|Junior|Mid-level|Senior",
  "strongest_skills": ["skill1","skill2","skill3"],
  "recommended_roles": [
    {{
      "role": "role name",
      "suitability_score": 0-100 integer,
      "reason": "brief why",
      "tech_stack_alignment": "comma-separated skills",
      "career_suitability": "brief path fit"
    }}
  ],
  "strengths": ["s1","s2"],
  "improvement_areas": ["a1","a2"],
  "career_path_suggestion": "one sentence"
}}"""
