from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from app.database.connection import get_db
from app.database.crud import (
    list_all_candidates,
    search_candidates_by_skill,
    get_candidate_by_id,
    delete_candidate,
    get_system_stats,
    create_ai_analysis,
    get_candidate_by_email,
    get_top_5_candidates,
)
from app.models.models import Candidate, AIAnalysis
from app.ai_engine.analyzer import safe_analyze_candidate, format_for_db
from app.utils.logger import logger
from app.utils.exceptions import CandidateNotFoundError


router = APIRouter(
    prefix="/candidates",
    tags=["Candidates"],
)

@router.get("")
def read_candidates(
    skip: int = 0,
    limit: int = 50,
    skill: str = None,
    db: Session = Depends(get_db)
):
    """
    GET /api/v1/candidates
    Returns candidate summaries. Can search by skill using optional ?skill= query parameter.
    """
    if skill:
        return search_candidates_by_skill(db, skill_name=skill)
    return list_all_candidates(db, skip=skip, limit=limit)


@router.get("/top-5")
def read_top_5_candidates(db: Session = Depends(get_db)):
    """
    GET /api/v1/candidates/top-5
    Returns the top 5 candidates by suitability score.
    """
    return get_top_5_candidates(db)


@router.get("/{candidate_id}")
def read_candidate(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    """
    GET /api/v1/candidates/{candidate_id}
    Returns full nested candidate profile. Raises 404 if candidate does not exist.
    """
    candidate_profile = get_candidate_by_id(db, candidate_id=candidate_id)
    if not candidate_profile:
        raise CandidateNotFoundError(candidate_id)
    return candidate_profile


@router.delete("/{candidate_id}")
def delete_candidate_endpoint(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    """
    DELETE /api/v1/candidates/{candidate_id}
    Deletes candidate and all related data. Returns 200 on success or 404 if not found.
    """
    success = delete_candidate(db, candidate_id)
    if not success:
        raise CandidateNotFoundError(candidate_id)
    return {"deleted": True, "candidate_id": candidate_id}


@router.get("/{candidate_id}/analysis")
def get_candidate_analysis(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    """
    GET /api/v1/candidates/{candidate_id}/analysis
    Returns only the AI analysis for a candidate, or a message if not yet run.
    """
    candidate_profile = get_candidate_by_id(db, candidate_id=candidate_id)
    if not candidate_profile:
        raise CandidateNotFoundError(candidate_id)
    
    ai_analysis = candidate_profile.get("ai_analysis")
    if not ai_analysis:
        return {
            "candidate_id": candidate_id,
            "analysis": None,
            "message": "AI analysis not yet run for this candidate"
        }
    return ai_analysis


@router.post("/{candidate_id}/reanalyze")
async def reanalyze_candidate(
    candidate_id: int,
    db: Session = Depends(get_db)
):
    """
    POST /api/v1/candidates/{candidate_id}/reanalyze
    Re-runs Gemini AI analysis on an existing candidate using stored data.
    Updates the existing analysis (if present) or creates a new one.
    Returns the updated candidate profile.
    """
    candidate = db.query(Candidate).filter(Candidate.candidate_id == candidate_id).first()
    if not candidate:
        raise CandidateNotFoundError(candidate_id)
    
    # Reconstruct parsed dict from DB data
    parsed = {
        "full_name": candidate.full_name,
        "email": candidate.email,
        "phone": candidate.phone,
        "linkedin": candidate.linkedin,
        "github": candidate.github,
        "portfolio": candidate.portfolio,
        "address": candidate.address,
        "education": [
            {
                "degree": edu.degree,
                "institution": edu.institution,
                "year": edu.year,
                "cgpa": edu.cgpa
            }
            for edu in candidate.education
        ],
        "experience": [
            {
                "company_name": exp.company_name,
                "role": exp.role,
                "duration": exp.duration,
                "description": exp.description
            }
            for exp in candidate.experience
        ],
        "skills": {
            "technical": [sk.skill_name for sk in candidate.skills if sk.skill_type == "technical"],
            "soft": [sk.skill_name for sk in candidate.skills if sk.skill_type == "soft"],
            "languages": [sk.skill_name for sk in candidate.skills if sk.skill_type in ("language", "languages")]
        }
    }
    
    # Run Gemini AI analysis
    analysis = safe_analyze_candidate(parsed)
    
    # Upsert into ai_analysis table
    if analysis:
        db_analysis = format_for_db(analysis)
        # Check if existing analysis exists
        existing = db.query(AIAnalysis).filter(AIAnalysis.candidate_id == candidate_id).first()
        if existing:
            # Update existing
            existing.candidate_summary = db_analysis["candidate_summary"]
            existing.recommended_roles = db_analysis["recommended_roles"]
            existing.suitability_scores = db_analysis["suitability_scores"]
            existing.strengths = db_analysis["strengths"]
            existing.improvement_areas = db_analysis["improvement_areas"]
            existing.strongest_skills = db_analysis["strongest_skills"]
            existing.domain = db_analysis["domain"]
            existing.seniority_level = db_analysis["seniority_level"]
            db.commit()
        else:
            # Create new
            create_ai_analysis(db, candidate_id, db_analysis)
            db.commit()
    
    # Return updated profile
    return get_candidate_by_id(db, candidate_id)
