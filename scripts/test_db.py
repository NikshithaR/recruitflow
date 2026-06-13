
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database.connection import SessionLocal, engine, Base
from app.models.models import Candidate, Education, Experience, Skill
from app.database.crud import create_candidate, create_education, create_experience, create_skills, save_parsed_resume
from app.parser.resume_parser import extract_name, extract_email, extract_education, extract_experience, extract_skills


def init_db():
    Base.metadata.create_all(bind=engine)


def test_insert():
    init_db()
    db = SessionLocal()
    try:
        print("Testing manual insert...")
        test_parsed = {
            "full_name": "Test User",
            "email": "test@test.com",
            "phone": "+1234567890",
            "education": [
                {
                    "degree": "B.Tech",
                    "institution": "Test University",
                    "year": 2024,
                    "cgpa": 3.8
                }
            ],
            "experience": [
                {
                    "company_name": "Test Corp",
                    "role": "Software Engineer",
                    "duration": "2 years",
                    "description": "Did things"
                }
            ],
            "skills": {
                "technical": ["Python", "FastAPI"],
                "soft": ["Leadership"],
                "languages": ["English"]
            }
        }

        result = save_parsed_resume(db, test_parsed)
        print("Save result:", result)

        print("\nNow querying all candidates...")
        candidates = db.query(Candidate).all()
        for candidate in candidates:
            print("Candidate:", candidate.candidate_id, candidate.full_name)
            print("Education:", candidate.education)

    except Exception as e:
        print("\nError!")
        print(e)
        import traceback
        traceback.print_exc()
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    test_insert()

