
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from app.database.connection import SessionLocal
from app.database.crud import get_candidate_by_id
from app.models.models import Candidate, AIAnalysis
db = SessionLocal()

# Let's print candidate 2's AI analysis
print("=== CANDIDATE 2")
candidate = db.query(Candidate).filter(Candidate.candidate_id ==2).first()
if candidate:
    print("Name:", candidate.full_name)
    print("Has analysis:", candidate.ai_analysis)
    if candidate.ai_analysis:
        analysis = candidate.ai_analysis[0] if isinstance(candidate.ai_analysis, list) else candidate.ai_analysis
        print("analysis.recommended_roles:", type(analysis.recommended_roles))
        print("analysis.recommended_roles value:", analysis.recommended_roles)
        print("analysis.domain:", analysis.domain)
        print("analysis.seniority_level:", analysis.seniority_level)

# Now let's re-analyze candidate 2 with the new two-layer system!
from app.ai_engine.analyzer import safe_analyze_candidate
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

print("\n=== CALLING safe_analyze_candidate WITH NEW TWO-LAYER SYSTEM")
analysis = safe_analyze_candidate(parsed)
if analysis:
    print("Analysis received:", analysis)
    print("Type of recommended_roles", type(analysis['recommended_roles']))
    print("recommended_roles len:", len(analysis['recommended_roles']))

# Now update the database with the new analysis
from app.ai_engine.analyzer import format_for_db
db_analysis = format_for_db(analysis)
print("\n=== DB Analysis Dict:", db_analysis)

existing = db.query(AIAnalysis).filter(AIAnalysis.candidate_id ==2).first()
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
    from app.database.crud import create_ai_analysis
    create_ai_analysis(db, 2, db_analysis)

db.commit()
print("\n=== Updated database successfully!")

db.close()
