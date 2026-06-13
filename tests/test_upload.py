import os
import io
import shutil
import pytest
from fastapi.testclient import TestClient
from unittest.mock import patch
from main import app
import app.routes.upload as upload_module

client = TestClient(app)

@pytest.fixture(autouse=True)
def setup_and_teardown_uploads():
    """
    Fixture to isolate upload files by redirecting the UPLOAD_DIR
    to a test directory, and cleaning it up after every test.
    """
    original_dir = upload_module.UPLOAD_DIR
    test_upload_dir = "test_uploads"
    
    # Redirect upload directory
    upload_module.UPLOAD_DIR = test_upload_dir
    os.makedirs(test_upload_dir, exist_ok=True)
    
    yield
    
    # Teardown and clean up test directory
    if os.path.exists(test_upload_dir):
        shutil.rmtree(test_upload_dir)
        
    # Restore original upload directory
    upload_module.UPLOAD_DIR = original_dir


@patch("app.routes.upload.safe_analyze_candidate")
@patch("app.routes.upload.parse_resume")
def test_upload_valid_pdf(mock_parse, mock_analyze):
    """
    Test uploading 1 valid PDF file. Should be accepted.
    """
    mock_parse.return_value = {"full_name": "Test Candidate", "email": "test@example.com"}
    mock_analyze.return_value = {
        "candidate_summary": "Test Summary",
        "domain": "Backend Engineering",
        "seniority_level": "Mid-level",
        "recommended_roles": [{"role": "Python Developer", "suitability_score": 90}]
    }
    file_content = b"%PDF-1.4 mock pdf content"
    files = [
        ("files", ("resume.pdf", io.BytesIO(file_content), "application/pdf"))
    ]
    response = client.post("/api/v1/upload", files=files)
    assert response.status_code == 200
    data = response.json()
    assert data["total_accepted"] == 1
    assert data["total_rejected"] == 0
    assert len(data["accepted"]) == 1
    assert data["accepted"][0]["saved_as"].endswith("_resume.pdf")
    assert data["accepted"][0]["parsed"]["full_name"] == "Test Candidate"
    assert data["accepted"][0]["ai_analysis"]["domain"] == "Backend Engineering"
    
    # Verify the file is actually written to the disk in test directory
    saved_path = os.path.join(upload_module.UPLOAD_DIR, data["accepted"][0]["saved_as"])
    assert os.path.exists(saved_path)


@patch("app.routes.upload.safe_analyze_candidate")
@patch("app.routes.upload.parse_resume")
def test_upload_valid_docx(mock_parse, mock_analyze):
    """
    Test uploading 1 valid DOCX file. Should be accepted.
    """
    mock_parse.return_value = {"full_name": "Test Candidate", "email": "test@example.com"}
    mock_analyze.return_value = {
        "candidate_summary": "Test Summary",
        "domain": "Backend Engineering",
        "seniority_level": "Mid-level",
        "recommended_roles": [{"role": "Python Developer", "suitability_score": 90}]
    }
    file_content = b"mock docx content"
    mime_docx = "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    files = [
        ("files", ("resume.docx", io.BytesIO(file_content), mime_docx))
    ]
    response = client.post("/api/v1/upload", files=files)
    assert response.status_code == 200
    data = response.json()
    assert data["total_accepted"] == 1
    assert data["total_rejected"] == 0
    assert len(data["accepted"]) == 1
    assert data["accepted"][0]["saved_as"].endswith("_resume.docx")
    assert data["accepted"][0]["parsed"]["full_name"] == "Test Candidate"
    assert data["accepted"][0]["ai_analysis"]["domain"] == "Backend Engineering"
    
    # Verify file is saved
    saved_path = os.path.join(upload_module.UPLOAD_DIR, data["accepted"][0]["saved_as"])
    assert os.path.exists(saved_path)


@patch("app.routes.upload.safe_analyze_candidate")
@patch("app.routes.upload.parse_resume")
def test_upload_mixed_batch(mock_parse, mock_analyze):
    """
    Test uploading a mixed batch of files (1 PDF + 1 invalid .txt).
    The PDF should be accepted/saved and the TXT rejected.
    """
    mock_parse.return_value = {"full_name": "Test Candidate", "email": "test@example.com"}
    mock_analyze.return_value = {
        "candidate_summary": "Test Summary",
        "domain": "Backend Engineering",
        "seniority_level": "Mid-level",
        "recommended_roles": [{"role": "Python Developer", "suitability_score": 90}]
    }
    files = [
        ("files", ("resume.pdf", io.BytesIO(b"%PDF-1.4 mock pdf content"), "application/pdf")),
        ("files", ("notes.txt", io.BytesIO(b"plain text content"), "text/plain"))
    ]
    response = client.post("/api/v1/upload", files=files)
    assert response.status_code == 200
    data = response.json()
    assert data["total_accepted"] == 1
    assert data["total_rejected"] == 1
    assert len(data["accepted"]) == 1
    assert data["accepted"][0]["saved_as"].endswith("_resume.pdf")
    assert data["accepted"][0]["ai_analysis"]["domain"] == "Backend Engineering"
    assert data["rejected"][0]["filename"] == "notes.txt"
    assert data["rejected"][0]["reason"] == "Unsupported file type"
    
    # Check that PDF exists but TXT was never saved
    assert os.path.exists(os.path.join(upload_module.UPLOAD_DIR, data["accepted"][0]["saved_as"]))
    assert not os.path.exists(os.path.join(upload_module.UPLOAD_DIR, "notes.txt"))


def test_upload_file_over_5mb():
    """
    Test uploading a file larger than 5MB. Should be rejected with size reason.
    """
    # 6MB mock file size
    large_content = b"x" * (6 * 1024 * 1024)
    files = [
        ("files", ("large_resume.pdf", io.BytesIO(large_content), "application/pdf"))
    ]
    response = client.post("/api/v1/upload", files=files)
    assert response.status_code == 422
    data = response.json()
    assert data["total_accepted"] == 0
    assert data["total_rejected"] == 1
    assert data["rejected"][0]["filename"] == "large_resume.pdf"
    assert data["rejected"][0]["reason"] == "File too large (max 5MB)"


def test_upload_no_files():
    """
    Test uploading with no files parameter. Should return 422 Unprocessable Entity.
    """
    response = client.post("/api/v1/upload")
    assert response.status_code == 422
