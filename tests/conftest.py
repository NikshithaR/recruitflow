import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from fastapi.testclient import TestClient
from app.database.connection import Base, get_db
from main import app
# Import all models to ensure they are registered with Base metadata
from app.models.models import Candidate, Education, Experience, Skill, AIAnalysis

# Using file-based SQLite ensures that separate sessions (e.g. within TestClient API requests)
# can access the tables created during conftest setup.
SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"

@pytest.fixture(scope="session")
def db_engine():
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False}
    )
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    if os.path.exists("./test.db"):
        try:
            os.remove("./test.db")
        except Exception:
            pass

@pytest.fixture(scope="function")
def db(db_engine):
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=db_engine)
    session = TestingSessionLocal()
    
    def override_get_db():
        db_session = TestingSessionLocal()
        try:
            yield db_session
        finally:
            db_session.close()
            
    app.dependency_overrides[get_db] = override_get_db
    
    try:
        yield session
    finally:
        session.rollback()
        session.close()
        app.dependency_overrides.pop(get_db, None)

@pytest.fixture
def client(db):
    return TestClient(app)

@pytest.fixture
def sample_parsed_dict():
    return {
        "full_name": "Test Candidate",
        "email": "test@example.com",
        "phone": "555-123-4567",
        "linkedin": "https://linkedin.com/in/test",
        "github": "https://github.com/test",
        "portfolio": "https://test.dev",
        "address": "123 Test St, Test City, TC 12345",
        "education": [
            {
                "degree": "Bachelor of Science",
                "institution": "Test University",
                "year": 2020,
                "cgpa": 3.8
            }
        ],
        "experience": [
            {
                "company_name": "Test Corp",
                "role": "Software Engineer",
                "duration": "2020-Present",
                "description": "Worked on test projects"
            }
        ],
        "projects": [
            {
                "title": "Test Project",
                "description": "A test project"
            }
        ],
        "certifications": ["Test Certification"],
        "skills": {
            "technical": ["Python", "FastAPI", "SQL"],
            "soft": ["Communication", "Teamwork"],
            "languages": ["English"]
        },
        "total_experience_years": 4.0,
        "missing_fields": []
    }

@pytest.fixture
def sample_pdf_bytes():
    # Minimal valid PDF
    return b"%PDF-1.4\n1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n2 0 obj\n<< /Type /Pages /Kids [] /Count 0 >>\nendobj\nxref\n0 3\n0000000000 65535 f \n0000000009 00000 n \n0000000058 00000 n \ntrailer\n<< /Size 3 /Root 1 0 R >>\nstartxref\n115\n%%EOF"

@pytest.fixture
def mock_gemini_response():
    return {
        "candidate_summary": "Test candidate summary",
        "domain": "Software Engineering",
        "primary_skillset": ["Python", "FastAPI"],
        "recommended_roles": ["Software Engineer", "Backend Developer"],
        "suitability_scores": {
            "Software Engineer": 90,
            "Backend Developer": 85
        },
        "ai_insights": "Strong technical skills in Python and FastAPI"
    }
