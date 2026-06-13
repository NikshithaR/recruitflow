import pytest
from sqlalchemy.orm import Session
from app.database.crud import (
    create_candidate,
    create_skills,
    save_parsed_resume,
    get_candidate_by_id,
    list_all_candidates,
    search_candidates_by_skill,
    create_ai_analysis
)
from app.models.models import Skill

def test_create_candidate(db: Session):
    """
    Test creating a basic candidate and verifying the autoincrement ID is generated.
    """
    parsed = {
        "full_name": "John Doe",
        "email": "john@example.com",
        "phone": "1234567890",
        "linkedin": "linkedin.com/in/johndoe",
        "github": "github.com/johndoe",
        "portfolio": "johndoe.com",
        "address": "123 Main St"
    }
    candidate = create_candidate(db, parsed)
    # Check that candidate_id is set
    assert candidate.candidate_id is not None
    assert candidate.full_name == "John Doe"
    assert candidate.email == "john@example.com"


def test_duplicate_detection(db: Session):
    """
    Test that uploading two resumes with the same email returns a duplicate status.
    """
    parsed = {
        "full_name": "Duplicate Candidate",
        "email": "dup@example.com",
        "phone": "9998887776"
    }
    
    # Initial save
    res1 = save_parsed_resume(db, parsed)
    assert res1["status"] == "created"
    assert res1["candidate_id"] is not None
    
    # Second save with identical email address
    res2 = save_parsed_resume(db, parsed)
    assert res2["status"] == "duplicate"
    assert res2["candidate_id"] == res1["candidate_id"]


def test_create_skills_grouped(db: Session):
    """
    Test inserting categorized skills and confirming they populate with correct skill_types.
    """
    candidate_parsed = {
        "full_name": "Skill Tester",
        "email": "tester@example.com"
    }
    candidate = create_candidate(db, candidate_parsed)
    
    skills_dict = {
        "technical": ["Python", "FastAPI"],
        "soft": ["Leadership"],
        "languages": ["English"]
    }
    create_skills(db, candidate.candidate_id, skills_dict)
    
    # Fetch skill rows from database directly
    skills = db.query(Skill).filter(Skill.candidate_id == candidate.candidate_id).all()
    assert len(skills) == 4
    
    # Group skills by type and check names
    tech = [s.skill_name for s in skills if s.skill_type == "technical"]
    soft = [s.skill_name for s in skills if s.skill_type == "soft"]
    lang = [s.skill_name for s in skills if s.skill_type == "language"]
    
    assert "Python" in tech
    assert "FastAPI" in tech
    assert "Leadership" in soft
    assert "English" in lang


def test_get_candidate_by_id(db: Session):
    """
    Test storing and retrieving a full candidate profile and checking the serialized structure.
    """
    parsed_full = {
        "full_name": "Alice Mercer",
        "email": "alice@example.com",
        "phone": "+1-555-0199",
        "linkedin": "linkedin.com/in/alice",
        "github": "github.com/alice",
        "portfolio": "alice.dev",
        "address": "San Francisco, CA",
        "education": [
            {"degree": "Bachelor of Science", "institution": "Stanford", "year": 2022, "cgpa": 3.9}
        ],
        "experience": [
            {"company_name": "Google", "role": "Software Engineer", "duration": "2021 - Present", "description": "Backend development"}
        ],
        "skills": {
            "technical": ["Python", "FastAPI", "SQL"],
            "soft": ["Communication"],
            "languages": ["English"]
        }
    }
    
    res = save_parsed_resume(db, parsed_full)
    cid = res["candidate_id"]
    
    # Inject a mock AI analysis for the candidate
    analysis_data = {
        "candidate_summary": "Highly suitable candidate",
        "recommended_roles": ["Backend Developer", "Systems Engineer"],
        "suitability_scores": {"Backend Developer": 9.5},
        "strengths": ["FastAPI", "Python"]
    }
    create_ai_analysis(db, cid, analysis_data)
    
    # Get nested serialized profile
    profile = get_candidate_by_id(db, cid)
    assert profile is not None
    assert profile["full_name"] == "Alice Mercer"
    assert profile["email"] == "alice@example.com"
    
    # Verify sub-elements are serialized correctly
    assert len(profile["education"]) == 1
    assert profile["education"][0]["degree"] == "Bachelor of Science"
    assert profile["education"][0]["institution"] == "Stanford"
    
    assert len(profile["experience"]) == 1
    assert profile["experience"][0]["company_name"] == "Google"
    
    assert "Python" in profile["skills"]["technical"]
    assert "Communication" in profile["skills"]["soft"]
    assert "English" in profile["skills"]["languages"]
    
    assert profile["ai_analysis"] is not None
    assert profile["ai_analysis"]["candidate_summary"] == "Highly suitable candidate"
    assert "Backend Developer" in profile["ai_analysis"]["recommended_roles"]


def test_list_candidates_pagination(db: Session):
    """
    Test listing candidates with pagination (limit and offset checks).
    """
    for i in range(5):
        parsed = {
            "full_name": f"Candidate {i}",
            "email": f"candidate{i}@example.com"
        }
        save_parsed_resume(db, parsed)
        
    # Get page 1 (limit 2)
    page_1 = list_all_candidates(db, skip=0, limit=2)
    assert len(page_1) == 2
    assert page_1[0]["full_name"] == "Candidate 0"
    assert page_1[1]["full_name"] == "Candidate 1"
    
    # Get page 2 (limit 2)
    page_2 = list_all_candidates(db, skip=2, limit=2)
    assert len(page_2) == 2
    assert page_2[0]["full_name"] == "Candidate 2"
    assert page_2[1]["full_name"] == "Candidate 3"


def test_search_by_skill(db: Session):
    """
    Test searching for candidates by matching skills case-insensitively.
    """
    c1 = {
        "full_name": "Alice Developer",
        "email": "alice@example.com",
        "skills": {"technical": ["Python", "FastAPI"], "soft": [], "languages": []}
    }
    c2 = {
        "full_name": "Bob Designer",
        "email": "bob@example.com",
        "skills": {"technical": ["Figma", "CSS"], "soft": [], "languages": []}
    }
    c3 = {
        "full_name": "Charlie Engineer",
        "email": "charlie@example.com",
        "skills": {"technical": ["python", "SQL"], "soft": [], "languages": []}
    }
    
    save_parsed_resume(db, c1)
    save_parsed_resume(db, c2)
    save_parsed_resume(db, c3)
    
    # Search for "python" case-insensitively
    results = search_candidates_by_skill(db, "python")
    assert len(results) == 2
    
    matched_names = [r["full_name"] for r in results]
    assert "Alice Developer" in matched_names
    assert "Charlie Engineer" in matched_names
    assert "Bob Designer" not in matched_names
