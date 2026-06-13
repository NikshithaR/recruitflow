"""
Day 6 — Task 6: Unit and integration tests for full pipeline, endpoints, and error handling.
"""
import os
import io
import shutil
import pytest
from fastapi.testclient import TestClient
from main import app
import app.routes.upload as upload_module
from unittest.mock import patch, MagicMock
from app.database.crud import save_parsed_resume, get_candidate_by_id

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_and_teardown_uploads():
    """
    Fixture to isolate upload files by redirecting the UPLOAD_DIR
    to a test directory, and cleaning it up after every test.
    """
    original_dir = upload_module.UPLOAD_DIR
    test_upload_dir = "test_uploads_pipeline"
    
    # Redirect upload directory
    upload_module.UPLOAD_DIR = test_upload_dir
    os.makedirs(test_upload_dir, exist_ok=True)
    
    yield
    
    # Teardown and clean up test directory
    if os.path.exists(test_upload_dir):
        shutil.rmtree(test_upload_dir)
        
    # Restore original upload directory
    upload_module.UPLOAD_DIR = original_dir

def test_full_pipeline_success(db):
    """Test that a valid resume is processed correctly with AI analysis."""
    # Create a sample resume file with enough content
    resume_content = """Name: Test Candidate
Email: test@example.com
Phone: (555) 123-4567
Address: 123 Test Street, Test City, Test Country
Education: Bachelor of Science in Computer Science, Test University, 2020, 3.8
Experience: Software Engineer, TechCorp, 2020-2024, Developed full-stack web applications using Python and React. Led a team of 3 junior developers.
Skills: Python, JavaScript, React, SQL, Git, Docker, AWS
Languages: English, Spanish
"""
    
    files = [("files", ("test_resume.pdf", io.BytesIO(resume_content.encode()), "application/pdf"))]
    
    # Mock pipeline functions to avoid external dependencies
    with patch("app.utils.pipeline.extract_text") as mock_extract, \
         patch("app.utils.pipeline.parse_resume") as mock_parse, \
         patch("app.utils.pipeline.safe_analyze_candidate") as mock_analyze:
        
        mock_extract.return_value = resume_content
        mock_parse.return_value = {
            "full_name": "Test Candidate",
            "email": "test@example.com",
            "phone": "(555) 123-4567",
            "address": "123 Test Street, Test City, Test Country",
            "education": [{"degree": "Bachelor of Science in Computer Science", "institution": "Test University", "year": 2020, "cgpa": 3.8}],
            "experience": [{"company_name": "TechCorp", "role": "Software Engineer", "duration": "2020-2024", "description": "Developed full-stack web applications using Python and React."}],
            "skills": {"technical": ["Python", "JavaScript", "React", "SQL", "Git", "Docker", "AWS"], "soft": [], "languages": ["English", "Spanish"]}
        }
        mock_analyze.return_value = {
            "candidate_summary": "Strong full-stack engineer with 4 years of experience.",
            "recommended_roles": [{"role": "Senior Software Engineer", "suitability_score": 90}],
            "domain": "Software Engineering",
            "seniority_level": "Mid-level"
        }
        
        response = client.post("/api/v1/upload", files=files)
        assert response.status_code == 200
        data = response.json()
        assert "accepted" in data
        assert "rejected" in data
        assert len(data["accepted"]) == 1
        assert len(data["rejected"]) == 0
        assert data["accepted"][0]["candidate_id"] is not None
        assert data["accepted"][0]["status"] == "created"
        assert data["accepted"][0]["ai_analysis"] is not None

def test_pipeline_duplicate_resume(db):
    """Test that uploading the same resume twice marks it as duplicate."""
    # First upload
    parsed = {
        "full_name": "Duplicate Test",
        "email": "duplicate@example.com",
        "phone": "(555) 555-5555",
        "address": "",
        "education": [],
        "experience": [],
        "skills": {}
    }
    save_parsed_resume(db, parsed)
    
    # Second upload via API
    resume_content = "Name: Duplicate Test\nEmail: duplicate@example.com\n" + "x" * 100
    files = [("files", ("duplicate.pdf", io.BytesIO(resume_content.encode()), "application/pdf"))]
    
    with patch("app.utils.pipeline.extract_text") as mock_extract, \
         patch("app.utils.pipeline.parse_resume") as mock_parse:
        mock_extract.return_value = resume_content
        mock_parse.return_value = parsed
        
        response = client.post("/api/v1/upload", files=files)
        assert response.status_code == 200
        data = response.json()
        assert len(data["accepted"]) == 1
        assert data["accepted"][0]["status"] == "duplicate"

def test_pipeline_gemini_failure_still_saves(db):
    """Test that candidate is still saved to DB even if Gemini AI fails."""
    resume_content = "Name: Gemini Fail Test\nEmail: gemini.fail@example.com\n" + "x" * 100
    files = [("files", ("gemini_fail.pdf", io.BytesIO(resume_content.encode()), "application/pdf"))]
    
    with patch("app.utils.pipeline.extract_text") as mock_extract, \
         patch("app.utils.pipeline.parse_resume") as mock_parse, \
         patch("app.utils.pipeline.safe_analyze_candidate") as mock_analyze:
        
        mock_extract.return_value = resume_content
        mock_parse.return_value = {
            "full_name": "Gemini Fail Test",
            "email": "gemini.fail@example.com",
            "phone": "",
            "address": "",
            "education": [],
            "experience": [],
            "skills": {}
        }
        mock_analyze.return_value = None  # Simulate Gemini failure
        
        response = client.post("/api/v1/upload", files=files)
        assert response.status_code == 200
        data = response.json()
        assert len(data["accepted"]) == 1
        assert data["accepted"][0]["ai_analysis"] is None
        
        # Verify candidate is in DB
        candidate = get_candidate_by_id(db, data["accepted"][0]["candidate_id"])
        assert candidate is not None

def test_pipeline_corrupted_pdf_rejected(db):
    """Test that a 'corrupted' file (no text extracted) is rejected."""
    resume_content = "short content"  # <100 chars
    files = [("files", ("corrupted.pdf", io.BytesIO(resume_content.encode()), "application/pdf"))]
    
    with patch("app.utils.pipeline.extract_text") as mock_extract:
        mock_extract.return_value = resume_content  # Short text triggers CorruptedFileError
        
        response = client.post("/api/v1/upload", files=files)
        assert response.status_code == 200 or response.status_code == 422
        data = response.json()
        assert len(data["rejected"]) >= 1

def test_pipeline_mixed_batch(db):
    """Test a batch with valid, duplicate, and invalid files."""
    # First create a duplicate candidate
    parsed_dupe = {
        "full_name": "Duplicate",
        "email": "dupe@example.com",
        "phone": "",
        "address": "",
        "education": [],
        "experience": [],
        "skills": {}
    }
    save_parsed_resume(db, parsed_dupe)
    
    # Upload 3 files: valid, duplicate, invalid
    long_text = "x" * 100
    files = [
        ("files", ("valid.pdf", io.BytesIO(f"Name: Valid\nEmail: valid@example.com\n{long_text}".encode()), "application/pdf")),
        ("files", ("duplicate.pdf", io.BytesIO(f"Name: Duplicate\nEmail: dupe@example.com\n{long_text}".encode()), "application/pdf")),
        ("files", ("invalid.txt", io.BytesIO(b"Invalid file"), "text/plain"))
    ]
    
    with patch("app.utils.pipeline.extract_text") as mock_extract, \
         patch("app.utils.pipeline.parse_resume") as mock_parse, \
         patch("app.utils.pipeline.safe_analyze_candidate") as mock_analyze:
        
        mock_extract.return_value = f"Some valid text here to pass corruption check {long_text}"
        mock_parse.side_effect = [
            {"full_name": "Valid", "email": "valid@example.com", "phone": "", "address": "", "education": [], "experience": [], "skills": {}},
            parsed_dupe
        ]
        mock_analyze.return_value = None
        
        response = client.post("/api/v1/upload", files=files)
        assert response.status_code == 200 or response.status_code == 422
        data = response.json()
        assert len(data["accepted"]) >= 1
        assert len(data["rejected"]) >= 1

def test_delete_candidate(db):
    """Test DELETE /api/v1/candidates/{candidate_id} endpoint."""
    # Create a candidate first
    parsed = {
        "full_name": "Delete Test",
        "email": "delete.test@example.com",
        "phone": "",
        "address": "",
        "education": [],
        "experience": [],
        "skills": {}
    }
    save_result = save_parsed_resume(db, parsed)
    candidate_id = save_result["candidate_id"]
    
    # Delete the candidate
    response = client.delete(f"/api/v1/candidates/{candidate_id}")
    assert response.status_code == 200
    assert response.json() == {"deleted": True, "candidate_id": candidate_id}
    
    # Verify candidate is gone
    response = client.get(f"/api/v1/candidates/{candidate_id}")
    assert response.status_code == 404

def test_reanalyze_endpoint(db):
    """Test POST /api/v1/candidates/{candidate_id}/reanalyze endpoint."""
    # Create a candidate
    parsed = {
        "full_name": "Reanalyze Test",
        "email": "reanalyze.test@example.com",
        "phone": "",
        "address": "",
        "education": [],
        "experience": [],
        "skills": {}
    }
    save_result = save_parsed_resume(db, parsed)
    candidate_id = save_result["candidate_id"]
    
    # Mock safe_analyze_candidate
    with patch("app.routes.candidates.safe_analyze_candidate") as mock_analyze:
        mock_analyze.return_value = {
            "candidate_summary": "Updated summary",
            "recommended_roles": [{"role": "Senior Engineer", "suitability_score": 95}],
            "domain": "Backend",
            "seniority_level": "Senior"
        }
        
        # Reanalyze
        response = client.post(f"/api/v1/candidates/{candidate_id}/reanalyze")
        assert response.status_code == 200
        data = response.json()
        assert data["ai_analysis"] is not None
        assert data["ai_analysis"]["domain"] == "Backend"

def test_stats_endpoint(db):
    """Test GET /api/v1/stats endpoint returns correct stats."""
    # Insert some test data
    candidate1 = {
        "full_name": "Stats Test 1",
        "email": "stats1@example.com",
        "phone": "",
        "address": "",
        "education": [],
        "experience": [],
        "skills": {}
    }
    candidate2 = {
        "full_name": "Stats Test 2",
        "email": "stats2@example.com",
        "phone": "",
        "address": "",
        "education": [],
        "experience": [],
        "skills": {}
    }
    save_parsed_resume(db, candidate1)
    save_parsed_resume(db, candidate2)
    
    # Get stats
    response = client.get("/api/v1/stats")
    assert response.status_code == 200
    stats = response.json()
    assert "total_candidates" in stats
    assert stats["total_candidates"] >= 2
