import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database.connection import SessionLocal
from app.models.models import Candidate
from app.ai_engine.analyzer import safe_analyze_candidate

def main():
    db = SessionLocal()
    try:
        candidate = db.query(Candidate).filter(Candidate.candidate_id == 2).first()
        if not candidate:
            print("Candidate not found")
            return
        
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
        
        print("Calling safe_analyze_candidate with:", parsed)
        analysis = safe_analyze_candidate(parsed)
        print("Analysis Result:", analysis)
        
    finally:
        db.close()

if __name__ == "__main__":
    main()
