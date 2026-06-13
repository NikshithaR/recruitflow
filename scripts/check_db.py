import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database.connection import SessionLocal
from app.models.models import Candidate, AIAnalysis

def main():
    db = SessionLocal()
    try:
        candidates = db.query(Candidate).all()
        print(f"Total Candidates Count: {len(candidates)}")
        
        for candidate in candidates:
            print(f"Candidate ID: {candidate.candidate_id}, Name: {candidate.full_name}, Email: {candidate.email}")
            
            ai_analyses = candidate.ai_analysis
            if ai_analyses:
                analysis = ai_analyses[0]
                print(f"  - Has AI Analysis: {analysis.analysis_id}")
                print(f"  - Recommended Roles: {analysis.recommended_roles}")
                print(f"  - Domain: {analysis.domain}")
                print(f"  - Seniority: {analysis.seniority_level}")
    finally:
        db.close()

if __name__ == "__main__":
    main()
