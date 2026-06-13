import json
from sqlalchemy.orm import Session
from app.models.models import Candidate, Education, Experience, Skill, AIAnalysis

# ==========================================
# Task 3 — Serializer Helpers (Private)
# ==========================================

def _serialize_candidate(candidate: Candidate) -> dict:
    """
    Serializes a Candidate ORM object into a dictionary.
    """
    return {
        "candidate_id": candidate.candidate_id,
        "full_name": candidate.full_name,
        "email": candidate.email,
        "phone": candidate.phone,
        "linkedin": candidate.linkedin,
        "github": candidate.github,
        "portfolio": candidate.portfolio,
        "address": candidate.address
    }

def _serialize_education(edu_list) -> list[dict]:
    """
    Serializes a list of Education ORM objects.
    """
    return [
        {
            "education_id": edu.education_id,
            "degree": edu.degree,
            "institution": edu.institution,
            "year": edu.year,
            "cgpa": edu.cgpa
        }
        for edu in edu_list
    ]

def _serialize_experience(exp_list) -> list[dict]:
    """
    Serializes a list of Experience ORM objects.
    """
    return [
        {
            "experience_id": exp.experience_id,
            "company_name": exp.company_name,
            "role": exp.role,
            "duration": exp.duration,
            "description": exp.description
        }
        for exp in exp_list
    ]

def _serialize_skills(skill_list) -> dict:
    """
    Groups flat skill rows by skill_type back into {technical, soft, languages}.
    """
    grouped = {
        "technical": [],
        "soft": [],
        "languages": []
    }
    for sk in skill_list:
        stype = sk.skill_type.lower() if sk.skill_type else ""
        if stype == "technical":
            grouped["technical"].append(sk.skill_name)
        elif stype == "soft":
            grouped["soft"].append(sk.skill_name)
        elif stype in ("language", "languages"):
            grouped["languages"].append(sk.skill_name)
    return grouped

def _serialize_ai_analysis(analysis) -> dict | None:
    """
    Serializes an AIAnalysis ORM object (or first item of relationship list)
    and parses recommended_roles, suitability_scores, and strengths back from JSON strings.
    """
    if not analysis:
        return None
    # Handle list relationship (if uselist=False was not configured on the relationship)
    if isinstance(analysis, list):
        if not analysis:
            return None
        analysis = analysis[0]
        
    def safe_json_loads(val):
        if not val:
            return []
        try:
            return json.loads(val)
        except:
            return []

    roles_list = safe_json_loads(analysis.recommended_roles) or []
    
    return {
        "analysis_id": analysis.analysis_id,
        "candidate_summary": analysis.candidate_summary,
        "domain": analysis.domain or "General",
        "seniority_level": analysis.seniority_level or "Unknown",
        "strongest_skills": safe_json_loads(analysis.strongest_skills),
        "recommended_roles": roles_list,
        "strengths": safe_json_loads(analysis.strengths),
        "improvement_areas": safe_json_loads(analysis.improvement_areas)
    }


# ==========================================
# Task 1 — Candidate Operations (Write/Create)
# ==========================================

def get_candidate_by_email(db: Session, email: str) -> Candidate | None:
    """
    Queries candidates table by email. Used for duplicate detection.
    """
    return db.query(Candidate).filter(Candidate.email == email).first()

def create_candidate(db: Session, parsed: dict) -> Candidate:
    """
    Inserts a candidate into the candidates table from the parsed dict.
    Flushes the transaction to populate candidate_id without committing.
    """
    db_candidate = Candidate(
        full_name=parsed.get("full_name"),
        email=parsed.get("email"),
        phone=parsed.get("phone"),
        linkedin=parsed.get("linkedin"),
        github=parsed.get("github"),
        portfolio=parsed.get("portfolio"),
        address=parsed.get("address")
    )
    db.add(db_candidate)
    db.flush()  # Populates candidate_id
    return db_candidate

def create_education(db: Session, candidate_id: int, education_list: list[dict]):
    """
    Bulk inserts education records for a candidate.
    """
    db_educations = [
        Education(
            candidate_id=candidate_id,
            degree=edu.get("degree"),
            institution=edu.get("institution"),
            year=edu.get("year"),
            cgpa=edu.get("cgpa")
        )
        for edu in education_list
    ]
    db.add_all(db_educations)
    db.flush()

def create_experience(db: Session, candidate_id: int, experience_list: list[dict]):
    """
    Bulk inserts experience records for a candidate.
    """
    db_experiences = [
        Experience(
            candidate_id=candidate_id,
            company_name=exp.get("company_name"),
            role=exp.get("role"),
            duration=exp.get("duration"),
            description=exp.get("description")
        )
        for exp in experience_list
    ]
    db.add_all(db_experiences)
    db.flush()

def create_skills(db: Session, candidate_id: int, skills_dict: dict):
    """
    Inserts each skill as a separate row mapped to skill_type.
    """
    db_skills = []
    
    for tech_skill in skills_dict.get("technical", []):
        db_skills.append(Skill(candidate_id=candidate_id, skill_name=tech_skill, skill_type="technical"))
        
    for soft_skill in skills_dict.get("soft", []):
        db_skills.append(Skill(candidate_id=candidate_id, skill_name=soft_skill, skill_type="soft"))
        
    for lang_skill in skills_dict.get("languages", []):
        db_skills.append(Skill(candidate_id=candidate_id, skill_name=lang_skill, skill_type="language"))
        
    db.add_all(db_skills)
    db.flush()

def create_ai_analysis(db: Session, candidate_id: int, analysis: dict) -> AIAnalysis:
    """
    Inserts AI analysis details, storing list/dict types as JSON strings.
    Supports updates by flushing and adding domain and seniority_level properties.
    """
    db_analysis = AIAnalysis(
        candidate_id=candidate_id,
        candidate_summary=analysis.get("candidate_summary"),
        recommended_roles=json.dumps(analysis.get("recommended_roles", [])) if isinstance(analysis.get("recommended_roles"), list) else analysis.get("recommended_roles"),
        suitability_scores=json.dumps(analysis.get("suitability_scores", {})) if isinstance(analysis.get("suitability_scores"), dict) else analysis.get("suitability_scores"),
        strengths=json.dumps(analysis.get("strengths", [])) if isinstance(analysis.get("strengths"), list) else analysis.get("strengths"),
        improvement_areas=json.dumps(analysis.get("improvement_areas", [])) if isinstance(analysis.get("improvement_areas"), list) else analysis.get("improvement_areas"),
        strongest_skills=json.dumps(analysis.get("strongest_skills", [])) if isinstance(analysis.get("strongest_skills"), list) else analysis.get("strongest_skills"),
        domain=analysis.get("domain"),
        seniority_level=analysis.get("seniority_level")
    )
    db.add(db_analysis)
    db.flush()
    return db_analysis

def save_parsed_resume(db: Session, parsed: dict) -> dict:
    """
    Orchestrates all inserts in a single transaction.
    Checks duplicate via email first. Rolls back entire transaction on any failure.
    """
    email = parsed.get("email")
    if email:
        existing = get_candidate_by_email(db, email)
        if existing:
            return {"status": "duplicate", "candidate_id": existing.candidate_id}
            
    # Atomically insert all components using a single transaction block
    try:
        # Create core candidate profile
        candidate = create_candidate(db, parsed)
        candidate_id = candidate.candidate_id
        
        # Save sub-tables
        if parsed.get("education"):
            create_education(db, candidate_id, parsed["education"])
            
        if parsed.get("experience"):
            create_experience(db, candidate_id, parsed["experience"])
            
        if parsed.get("skills"):
            create_skills(db, candidate_id, parsed["skills"])
            
        # Commit the transaction once all tables are populated successfully
        db.commit()
        return {"status": "created", "candidate_id": candidate_id}
    except Exception as e:
        db.rollback()
        raise e


# ==========================================
# Task 2 — Query Operations (Read)
# ==========================================

def get_candidate_by_id(db: Session, candidate_id: int) -> dict | None:
    """
    Fetches candidate row and all related data, returned as a nested serialized dictionary.
    """
    candidate = db.query(Candidate).filter(Candidate.candidate_id == candidate_id).first()
    if not candidate:
        return None
        
    return {
        "candidate_id": candidate.candidate_id,
        "full_name": candidate.full_name,
        "email": candidate.email,
        "phone": candidate.phone,
        "linkedin": candidate.linkedin,
        "github": candidate.github,
        "portfolio": candidate.portfolio,
        "address": candidate.address,
        "education": _serialize_education(candidate.education),
        "experience": _serialize_experience(candidate.experience),
        "skills": _serialize_skills(candidate.skills),
        "ai_analysis": _serialize_ai_analysis(candidate.ai_analysis),
        "projects": [],
        "certifications": []
    }

def list_all_candidates(db: Session, skip: int = 0, limit: int = 50) -> list[dict]:
    """
    Returns a paginated list of candidate summaries containing basic info only.
    """
    candidates = db.query(Candidate).offset(skip).limit(limit).all()
    results = []
    
    for c in candidates:
        skills_count = len(c.skills)
        
        # Extract top recommended role if AI analysis is present
        top_role = None
        top_score = None
        domain = None
        seniority_level = None
        analysis = c.ai_analysis
        if isinstance(analysis, list) and analysis:
            analysis = analysis[0]
            
        if analysis:
            domain = analysis.domain
            seniority_level = analysis.seniority_level
            
            if analysis.recommended_roles:
                try:
                    roles = json.loads(analysis.recommended_roles)
                    if roles and isinstance(roles, list) and len(roles) > 0:
                        top_role = roles[0].get("role")
                        top_score = roles[0].get("suitability_score")
                except:
                    pass
                
        results.append({
            "candidate_id": c.candidate_id,
            "full_name": c.full_name,
            "email": c.email,
            "total_skills_count": skills_count,
            "top_recommended_role": top_role,
            "suitability_score": top_score,
            "domain": domain,
            "seniority_level": seniority_level
        })
    return results

def search_candidates_by_skill(db: Session, skill_name: str) -> list[dict]:
    """
    Queries skills table case-insensitively and returns basic info of matching candidates.
    """
    matching_candidates = db.query(Candidate).join(Skill).filter(
        Skill.skill_name.ilike(f"%{skill_name}%")
    ).all()
    
    # Deduplicate matching candidates
    unique_candidates = []
    seen = set()
    for c in matching_candidates:
        if c.candidate_id not in seen:
            seen.add(c.candidate_id)
            unique_candidates.append(c)
            
    results = []
    for c in unique_candidates:
        skills_count = len(c.skills)
        
        # Extract top recommended role
        top_role = None
        top_score = None
        domain = None
        seniority_level = None
        analysis = c.ai_analysis
        if isinstance(analysis, list) and analysis:
            analysis = analysis[0]
            
        if analysis:
            domain = analysis.domain
            seniority_level = analysis.seniority_level
            
            if analysis.recommended_roles:
                try:
                    roles = json.loads(analysis.recommended_roles)
                    if roles and isinstance(roles, list) and len(roles) > 0:
                        top_role = roles[0].get("role")
                        top_score = roles[0].get("suitability_score")
                except:
                    pass
                
        results.append({
            "candidate_id": c.candidate_id,
            "full_name": c.full_name,
            "email": c.email,
            "total_skills_count": skills_count,
            "top_recommended_role": top_role,
            "suitability_score": top_score,
            "domain": domain,
            "seniority_level": seniority_level
        })
    return results

def delete_candidate(db: Session, candidate_id: int) -> bool:
    """
    Deletes a candidate by ID. Cascading deletes on other tables are handled automatically.
    """
    candidate = db.query(Candidate).filter(Candidate.candidate_id == candidate_id).first()
    if not candidate:
        return False
    db.delete(candidate)
    db.commit()
    return True

from sqlalchemy import func

def get_top_5_candidates(db: Session) -> list[dict]:
    """
    Returns top 5 candidates sorted by highest suitability score from first recommended role.
    """
    # Get all candidates with AI analysis
    candidates = db.query(Candidate).all()
    candidate_list = []
    
    for c in candidates:
        # Get AI analysis
        analysis = c.ai_analysis
        if isinstance(analysis, list) and analysis:
            analysis = analysis[0]
        
        # Get top role score
        top_score = 0
        top_role = None
        if analysis and analysis.recommended_roles:
            try:
                roles = json.loads(analysis.recommended_roles)
                if roles and len(roles) > 0:
                    top_role_data = roles[0]
                    top_score = top_role_data.get("suitability_score", 0)
                    top_role = top_role_data.get("role")
            except:
                pass
        
        skills_count = len(c.skills)
        
        candidate_list.append({
            "candidate_id": c.candidate_id,
            "full_name": c.full_name,
            "email": c.email,
            "phone": c.phone,
            "top_recommended_role": top_role,
            "suitability_score": top_score,
            "total_skills_count": skills_count,
            "domain": analysis.domain if analysis else "General"
        })
    
    # Sort by suitability score descending and take top 5
    candidate_list.sort(key=lambda x: x["suitability_score"], reverse=True)
    return candidate_list[:5]


def get_system_stats(db: Session) -> dict:
    """
    Day 6 — Task 2: Returns system-wide candidate stats.
    Queries count, seniority breakdown, top domains, and top skills.
    """
    total_candidates = db.query(Candidate).count()
    total_with_ai = db.query(AIAnalysis).count()
    
    # Query top domains (limited to top 5)
    domain_counts = db.query(AIAnalysis.domain, func.count(AIAnalysis.domain)) \
        .filter(AIAnalysis.domain != None) \
        .group_by(AIAnalysis.domain) \
        .order_by(func.count(AIAnalysis.domain).desc()) \
        .limit(5).all()
    top_domains = [d[0] for d in domain_counts]
    
    # Query top skills (limited to top 5)
    skill_counts = db.query(Skill.skill_name, func.count(Skill.skill_name)) \
        .filter(Skill.skill_name != None) \
        .group_by(Skill.skill_name) \
        .order_by(func.count(Skill.skill_name).desc()) \
        .limit(5).all()
    top_skills = [s[0] for s in skill_counts]
    
    # Query seniority level breakdown
    seniority_counts = db.query(AIAnalysis.seniority_level, func.count(AIAnalysis.seniority_level)) \
        .filter(AIAnalysis.seniority_level != None) \
        .group_by(AIAnalysis.seniority_level).all()
    seniority_breakdown = {s[0]: s[1] for s in seniority_counts}
    
    return {
        "total_candidates": total_candidates,
        "total_with_ai_analysis": total_with_ai,
        "top_domains": top_domains,
        "top_skills": top_skills,
        "seniority_breakdown": seniority_breakdown
    }
