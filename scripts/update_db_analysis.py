import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database.connection import SessionLocal
from app.models.models import Candidate, AIAnalysis
from app.ai_engine.analyzer import safe_analyze_candidate, format_for_db

def main():
    db = SessionLocal()
    try:
        candidate = db.query(Candidate).filter(Candidate.candidate_id == 2).first()
        if not candidate:
            print("Candidate not found")
            return
        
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
        
        analysis = safe_analyze_candidate(parsed)
        if analysis:
            db_analysis = format_for_db(analysis)
            # Check if existing analysis exists
            existing = db.query(AIAnalysis).filter(AIAnalysis.candidate_id == 2).first()
            if existing:
                existing.candidate_summary = db_analysis["candidate_summary"]
                existing.recommended_roles = db_analysis["recommended_roles"]
                existing.suitability_scores = db_analysis["suitability_scores"]
                existing.strengths = db_analysis["strengths"]
                existing.improvement_areas = db_analysis["improvement_areas"]
                existing.strongest_skills = db_analysis["strongest_skills"]
                existing.domain = db_analysis["domain"]
                existing.seniority_level = db_analysis["seniority_level"]
            else:
                new_analysis = AIAnalysis(
                    candidate_id=2,
                    candidate_summary=db_analysis["candidate_summary"],
                    recommended_roles=db_analysis["recommended_roles"],
                    suitability_scores=db_analysis["suitability_scores"],
                    strengths=db_analysis["strengths"],
                    improvement_areas=db_analysis["improvement_areas"],
                    strongest_skills=db_analysis["strongest_skills"],
                    domain=db_analysis["domain"],
                    seniority_level=db_analysis["seniority_level"]
                )
                db.add(new_analysis)
            db.commit()
            print("Updated analysis for candidate 2")
        else:
            print("Failed to get analysis")
    finally:
        db.close()

if __name__ == "__main__":
    main()
