
from .role_knowledge_base import ROLE_KNOWLEDGE_BASE, DOMAIN_TAXONOMY, SKILL_SYNONYMS


# Precompute reverse synonyms map for O(1) lookups instead of O(n)
SYNONYM_MAP = {}
for canonical, synonyms in SKILL_SYNONYMS.items():
    for syn in synonyms:
        SYNONYM_MAP[syn.lower()] = canonical


def get_canonical_skill(skill: str) -> str:
    """
    Takes a raw skill string and returns its canonical form using SKILL_SYNONYMS,
    or returns the skill itself if no synonym exists. Optimized O(1) lookup!
    """
    return SYNONYM_MAP.get(skill.lower(), skill.lower())


def skill_match_score(candidate_input: list[str] | set[str], role: dict) -> tuple[float, list[str], list[str]]:
    """
    Calculates skill match score with synonym support (0-100). 
    Accepts either a list of skills (computes canonical forms) OR a precomputed canonical set!
    """
    # Handle backward compatibility: if input is a list, compute canonical forms
    if isinstance(candidate_input, list):
        candidate_canonical = {get_canonical_skill(s) for s in candidate_input}
    else:  # already a set (canonical)
        candidate_canonical = candidate_input

    score = 0.0
    matched_skills = []
    missing_skills = []
    
    for req in role["required_skills"]:
        req_canon = get_canonical_skill(req)
        if req_canon in candidate_canonical:
            score += 30.0
            matched_skills.append(req)
        else:
            missing_skills.append(req)
    
    for pref in role["preferred_skills"]:
        pref_canon = get_canonical_skill(pref)
        if pref_canon in candidate_canonical:
            score += 8.0
            matched_skills.append(pref)
        else:
            missing_skills.append(pref)
    
    return min(100.0, score), matched_skills, missing_skills


def domain_alignment_score(candidate_input: list[str] | set[str], domain_tags: list[str]) -> float:
    """Calculates domain alignment using canonical skills - accepts list or precomputed set"""
    if isinstance(candidate_input, list):
        candidate_canonical = {get_canonical_skill(s) for s in candidate_input}
    else:
        candidate_canonical = candidate_input

    total_keywords = 0
    matched_keywords = 0

    for domain in domain_tags:
        if domain not in DOMAIN_TAXONOMY:
            continue
        # Convert domain keywords to canonical forms (could precompute these too)
        domain_canonical = [get_canonical_skill(k) for k in DOMAIN_TAXONOMY[domain]]
        total_keywords += len(domain_canonical)
        for kw in domain_canonical:
            if kw in candidate_canonical:
                matched_keywords += 1
    
    if total_keywords == 0:
        return 0.0
    return (matched_keywords / total_keywords) * 100.0


def experience_alignment_score(experience_list: list[dict], role_name: str) -> float:
    """Calculates experience alignment score with improved heuristics"""
    score = 0.0
    role_keywords = role_name.lower().replace("developer", "").replace("engineer", "").strip().split()
    
    for exp in experience_list:
        role_title = exp.get("role", "").lower()
        description = exp.get("description", "").lower()
        
        # Check for similar past roles
        if any(kw in role_title for kw in role_keywords):
            score += 40.0
        
        # Check for relevant keywords in description (but don't overcount)
        matched_in_desc = 0
        for kw in role_keywords:
            if kw in description:
                matched_in_desc += 1
        score += min(20.0, matched_in_desc * 10.0)  # Cap at 20
    
    return min(100.0, score)


def seniority_alignment_score(years: float | None, role: dict) -> float:
    """Calculates seniority alignment (Fresher < Junior < Mid-level < Senior)"""
    # First determine candidate seniority
    if years is None or years < 1:
        candidate_seniority = "Fresher"
    elif 1 <= years < 3:
        candidate_seniority = "Junior"
    elif 3 <= years < 7:
        candidate_seniority = "Mid-level"
    else:
        candidate_seniority = "Senior"
    
    # Get available seniorities for role
    role_seniorities = role.get("seniority_range", ["Fresher", "Junior", "Mid-level", "Senior"])
    
    # Create a scale
    scale = ["Fresher", "Junior", "Mid-level", "Senior"]
    c_idx = scale.index(candidate_seniority)
    
    # Find closest matching seniority in role's range
    best_score = 0.0
    for role_seniority in role_seniorities:
        if role_seniority not in scale:
            continue  # skip any seniority not in our known scale
        r_idx = scale.index(role_seniority)
        diff = abs(c_idx - r_idx)
        if diff == 0:
            best_score = 100.0
            break
        elif diff == 1:
            if 60.0 > best_score:
                best_score = 60.0
        elif diff == 2:
            if 20.0 > best_score:
                best_score = 20.0
        elif diff == 3:
            if 0.0 > best_score:
                best_score = 0.0
    
    return best_score


def detect_primary_domain(skills: list[str]) -> str:
    """Detects primary domain using canonical skills"""
    candidate_canonical = {get_canonical_skill(s) for s in skills}
    max_overlap = 0
    best_domain = "General"
    
    for domain, keywords in DOMAIN_TAXONOMY.items():
        overlap = 0
        domain_canonical = [get_canonical_skill(k) for k in keywords]
        for kw in domain_canonical:
            if kw in candidate_canonical:
                overlap += 1
        
        if overlap > max_overlap:
            max_overlap = overlap
            best_domain = domain
    
    return best_domain


def rank_all_roles(parsed: dict) -> list[dict]:
    """Scores all roles, returns top 10 sorted descending, scores >20 — optimized for performance"""
    candidate_skills = parsed.get("skills", {}).get("technical", [])
    experience_list = parsed.get("experience", [])
    total_years = parsed.get("total_experience_years")
    
    # PRECOMPUTE CANONICAL SKILLS ONCE for all calculations!
    candidate_canonical = {get_canonical_skill(s) for s in candidate_skills}
    
    scored_roles = []
    for role_name, role_data in ROLE_KNOWLEDGE_BASE.items():
        skill_score, matched_skills, missing_skills = skill_match_score(candidate_canonical, role_data)
        domain_score = domain_alignment_score(candidate_canonical, role_data.get("domain_tags", []))
        experience_score = experience_alignment_score(experience_list, role_name)
        seniority_score = seniority_alignment_score(total_years, role_data)
        
        composite_score = (
            (skill_score * 0.4) +
            (domain_score * 0.25) +
            (experience_score * 0.2) +
            (seniority_score * 0.15)
        )
        
        if composite_score > 20:
            scored_roles.append({
                "role": role_name,
                "composite_score": round(composite_score, 2),
                "breakdown": {
                    "skill_match": round(skill_score, 2),
                    "domain_alignment": round(domain_score, 2),
                    "experience_alignment": round(experience_score, 2),
                    "seniority_alignment": round(seniority_score, 2)
                },
                "matched_skills": matched_skills,
                "missing_skills": missing_skills
            })
    
    scored_roles.sort(key=lambda x: x["composite_score"], reverse=True)
    return scored_roles[:10]
