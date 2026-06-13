import pytest
from unittest.mock import patch
from app.parser.resume_parser import (
    extract_email,
    extract_phone,
    extract_linkedin,
    extract_skills,
    extract_total_experience_years,
    parse_resume
)

def test_extract_email():
    text = "Please reach out to me at candidate.test@gmail.com for questions."
    assert extract_email(text) == "candidate.test@gmail.com"

def test_extract_phone():
    text = "Contact: +91 98765 43210 or alternate phone 123-456-7890."
    assert extract_phone(text) == "+91 98765 43210"

def test_extract_linkedin():
    text = "LinkedIn profile is: https://www.linkedin.com/in/johndoe123 and GitHub is github.com/johndoe"
    assert extract_linkedin(text) == "https://www.linkedin.com/in/johndoe123"

def test_extract_skills_split():
    text = "Technical Skills: Python, FastAPI, React, Docker. Soft Skills: Communication, Leadership. Languages: English, Tamil."
    skills = extract_skills(text)
    assert "Python" in skills["technical"]
    assert "FastAPI" in skills["technical"]
    assert "React" in skills["technical"]
    assert "Docker" in skills["technical"]
    assert "Communication" in skills["soft"]
    assert "Leadership" in skills["soft"]
    assert "English" in skills["languages"]
    assert "Tamil" in skills["languages"]

def test_extract_experience_years():
    text = "Work History:\nSoftware Engineer at Google\nJan 2021 – Dec 2022\nWorked on backend code."
    assert extract_total_experience_years(text) == 2.0

def test_missing_fields():
    # Test resume text that is missing projects, certifications, and portfolio links
    sample_text = """
    Jane Smith
    jane.smith@example.com
    +91 98765 54321
    https://www.linkedin.com/in/janesmith
    
    Education:
    B.E. Computer Science, College of Engineering, 2023, CGPA 8.5
    
    Experience:
    Intern, Microsoft
    June 2022 - Aug 2022
    Supported development tasks.
    
    Skills:
    Java, Python, Communication, English
    """
    with patch("app.parser.resume_parser.extract_text") as mock_extract:
        mock_extract.return_value = sample_text
        parsed = parse_resume("mock_resume.pdf")
        
        # Verify fields missing list includes: projects, certifications, portfolio, github, address
        assert "projects" in parsed["missing_fields"]
        assert "certifications" in parsed["missing_fields"]
        assert "portfolio" in parsed["missing_fields"]
        assert "github" in parsed["missing_fields"]
        assert "address" in parsed["missing_fields"]
        assert "full_name" not in parsed["missing_fields"]

def test_parse_resume_pdf():
    sample_resume = """
    John Doe
    john.doe@example.com
    +91 98765 43210
    https://www.linkedin.com/in/johndoe
    https://github.com/johndoe
    www.johndoeportfolio.com
    123 Main Street, Pune, Maharashtra
    
    Education
    Bachelor of Technology, BITS Pilani, 2022, CGPA: 9.5
    
    Experience
    Google - Software Engineer
    Jan 2021 - Dec 2022
    Developed APIs using Python and FastAPI.
    
    Projects
    RecruitFlow Intelligence
    AI resume screening system.
    
    Certifications
    AWS Solutions Architect Associate
    
    Skills
    Python, FastAPI, Docker, Communication, English, Tamil
    """
    with patch("app.parser.resume_parser.extract_text") as mock_extract:
        mock_extract.return_value = sample_resume
        parsed = parse_resume("mock_resume.pdf")
        
        assert parsed["full_name"] == "John Doe"
        assert parsed["email"] == "john.doe@example.com"
        assert parsed["phone"] == "+91 98765 43210"
        assert parsed["linkedin"] == "https://www.linkedin.com/in/johndoe"
        assert parsed["github"] == "https://github.com/johndoe"
        assert parsed["portfolio"] == "www.johndoeportfolio.com"
        assert parsed["address"] == "123 Main Street, Pune, Maharashtra"
        assert len(parsed["education"]) == 1
        assert parsed["education"][0]["degree"] == "Bachelor of Technology"
        assert parsed["education"][0]["institution"] == "BITS Pilani"
        assert parsed["education"][0]["year"] == 2022
        assert parsed["education"][0]["cgpa"] == 9.5
        assert len(parsed["experience"]) == 1
        assert parsed["experience"][0]["company_name"] == "Google"
        assert parsed["experience"][0]["role"] == "Software Engineer"
        assert parsed["experience"][0]["duration"] == "Jan 2021 - Dec 2022"
        assert "FastAPI" in parsed["skills"]["technical"]
        assert "Communication" in parsed["skills"]["soft"]
        assert "English" in parsed["skills"]["languages"]
        assert parsed["total_experience_years"] == 2.0
        assert "projects" not in parsed["missing_fields"]
        assert "certifications" not in parsed["missing_fields"]
