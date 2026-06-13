import pytest
from unittest.mock import patch
from app.parser.resume_parser import parse_resume
from app.utils.parser_utils import clean_text


# Sample 1: Fresh graduate, single column, plain text
SAMPLE_1 = """
John Doe
john.doe@example.com
555-123-4567

Education
Bachelor of Computer Science
University of Example
2020-2024
GPA: 3.8

Skills
Python, Java, HTML, CSS
"""

# Sample 2: Mid-level engineer, two-column layout (tab-separated)
SAMPLE_2 = """
Jane Smith
jane.smith@company.com
+1-800-555-9876
Senior Software Engineer

Experience
Software Engineer\t\t\t\t\t2021-Present
Tech Corp Inc.\t\t\t\t\t\tNew York, NY
Developed scalable backend systems using FastAPI and PostgreSQL.

Skills
Python, FastAPI, PostgreSQL, Docker, AWS
"""

# Sample 3: Senior developer, heavy with dates and company names
SAMPLE_3 = """
Robert Williams
robert.williams@techlead.com
+1 (415) 123-4567

Skills
Python, Java, Kafka, Spark, AWS, Docker

Work History
Lead Developer, Cloud Solutions Ltd.
Jan 2019 - Dec 2023
Managed a team of 8 developers, delivered enterprise SaaS products.

Senior Developer, DataFlow Inc.
Mar 2015 - Dec 2018
Built real-time data pipelines using Kafka and Spark.

Education
M.S. Computer Science, Stanford University, 2014
B.S. Computer Engineering, UC Berkeley, 2010
"""

# Sample 4: Data scientist, lots of technical tools and certifications
SAMPLE_4 = """
Alice Johnson
alice.johnson@datascience.com
555-987-6543

Certifications
AWS Certified Machine Learning - Specialty
TensorFlow Developer Certificate
Deep Learning Specialization (Coursera)

Skills
Python, TensorFlow, PyTorch, Pandas, NumPy, Scikit-learn, SQL
"""

# Sample 5: Designer, soft skills heavy, minimal technical skills
SAMPLE_5 = """
Sarah Lee
sarah.lee@design.studio
555-456-7890

Profile
Creative and detail-oriented UI/UX designer with strong communication and teamwork skills.

Skills
Figma, Adobe XD, Photoshop
Communication, Teamwork, Creativity, Problem Solving
"""

# Sample 6: Non-English name (Tamil/Indian name), Indian phone format (+91)
SAMPLE_6 = """
Karthik Subramanian
karthik.subramanian@indiancompany.in
+91 98765 43210

Address
Chennai, Tamil Nadu, India 600001
"""

# Sample 7: Resume with LinkedIn + GitHub + Portfolio all present
SAMPLE_7 = """
Michael Chen
michael.chen@dev.io
555-321-6547

Links
LinkedIn: https://linkedin.com/in/michaelchen
GitHub: https://github.com/michaelchen-dev
Portfolio: https://michaelchen.dev
"""

# Sample 8: Resume with no certifications, no projects (tests missing_fields)
SAMPLE_8 = """
David Kim
david.kim@simpleemail.com
555-654-3210

Education
Bachelor of Arts
2018-2022
"""

# Sample 9: Resume with overlapping date ranges in experience
SAMPLE_9 = """
Emily Davis
emily.davis@consultant.com
555-789-0123

Experience
Freelance Consultant
2022-Present

Senior Consultant, Strategy Firm
2020-2023
"""

# Sample 10: Minimal resume — only name, email, one skill
SAMPLE_10 = """
Lisa Wang
lisa.wang@minimal.com

Python
"""


def test_sample_1():
    with patch('app.parser.resume_parser.extract_text') as mock_extract:
        mock_extract.return_value = SAMPLE_1
        parsed = parse_resume("dummy_path")
        assert parsed["email"] == "john.doe@example.com"
        assert parsed["phone"] == "555-123-4567"
        assert parsed["full_name"] == "John Doe"
        assert len(parsed["skills"]["technical"]) > 0
        assert "education" not in parsed["missing_fields"]


def test_sample_2():
    with patch('app.parser.resume_parser.extract_text') as mock_extract:
        mock_extract.return_value = SAMPLE_2
        parsed = parse_resume("dummy_path")
        assert parsed["email"] == "jane.smith@company.com"
        assert parsed["phone"] in ["+1-800-555-9876", "800-555-9876"]
        assert parsed["full_name"] == "Jane Smith"
        assert len(parsed["skills"]["technical"]) > 0


def test_sample_3():
    with patch('app.parser.resume_parser.extract_text') as mock_extract:
        mock_extract.return_value = SAMPLE_3
        parsed = parse_resume("dummy_path")
        assert parsed["email"] == "robert.williams@techlead.com"
        assert parsed["full_name"] == "Robert Williams"
        assert len(parsed["experience"]) >= 2


def test_sample_4():
    with patch('app.parser.resume_parser.extract_text') as mock_extract:
        mock_extract.return_value = SAMPLE_4
        parsed = parse_resume("dummy_path")
        assert parsed["email"] == "alice.johnson@datascience.com"
        assert parsed["full_name"] == "Alice Johnson"
        assert len(parsed["certifications"]) > 0
        assert "Python" in parsed["skills"]["technical"]


def test_sample_5():
    with patch('app.parser.resume_parser.extract_text') as mock_extract:
        mock_extract.return_value = SAMPLE_5
        parsed = parse_resume("dummy_path")
        assert parsed["email"] == "sarah.lee@design.studio"
        assert parsed["full_name"] == "Sarah Lee"
        assert len(parsed["skills"]["soft"]) > 0


def test_sample_6():
    with patch('app.parser.resume_parser.extract_text') as mock_extract:
        mock_extract.return_value = SAMPLE_6
        parsed = parse_resume("dummy_path")
        assert parsed["email"] == "karthik.subramanian@indiancompany.in"
        assert parsed["phone"] in ["+91 98765 43210", "98765 43210"]
        assert parsed["full_name"] == "Karthik Subramanian"


def test_sample_7():
    with patch('app.parser.resume_parser.extract_text') as mock_extract:
        mock_extract.return_value = SAMPLE_7
        parsed = parse_resume("dummy_path")
        assert parsed["email"] == "michael.chen@dev.io"
        assert parsed["full_name"] == "Michael Chen"
        assert "linkedin.com" in parsed["linkedin"]
        assert "github.com" in parsed["github"]
        assert parsed["portfolio"] is not None


def test_sample_8():
    with patch('app.parser.resume_parser.extract_text') as mock_extract:
        mock_extract.return_value = SAMPLE_8
        parsed = parse_resume("dummy_path")
        assert parsed["email"] == "david.kim@simpleemail.com"
        assert parsed["full_name"] == "David Kim"
        assert "certifications" in parsed["missing_fields"]
        assert "projects" in parsed["missing_fields"]


def test_sample_9():
    with patch('app.parser.resume_parser.extract_text') as mock_extract:
        mock_extract.return_value = SAMPLE_9
        parsed = parse_resume("dummy_path")
        assert parsed["email"] == "emily.davis@consultant.com"
        assert parsed["full_name"] == "Emily Davis"
        assert len(parsed["experience"]) >= 2


def test_sample_10():
    with patch('app.parser.resume_parser.extract_text') as mock_extract:
        mock_extract.return_value = SAMPLE_10
        parsed = parse_resume("dummy_path")
        assert parsed["email"] == "lisa.wang@minimal.com"
        assert parsed["full_name"] == "Lisa Wang"
        assert "Python" in parsed["skills"]["technical"]


def accuracy_report():
    samples = [
        ("Sample 1", SAMPLE_1, {
            "email": "john.doe@example.com",
            "phone": "555-123-4567",
            "name": "John Doe",
            "skills_expected": True,
            "missing_fields_expected": []
        }),
        ("Sample 2", SAMPLE_2, {
            "email": "jane.smith@company.com",
            "phone": "+1-800-555-9876",
            "name": "Jane Smith",
            "skills_expected": True,
            "missing_fields_expected": []
        }),
        ("Sample 3", SAMPLE_3, {
            "email": "robert.williams@techlead.com",
            "phone": "+1 (415) 123-4567",
            "name": "Robert Williams",
            "skills_expected": True,
            "missing_fields_expected": []
        }),
        ("Sample 4", SAMPLE_4, {
            "email": "alice.johnson@datascience.com",
            "phone": "555-987-6543",
            "name": "Alice Johnson",
            "skills_expected": True,
            "missing_fields_expected": []
        }),
        ("Sample 5", SAMPLE_5, {
            "email": "sarah.lee@design.studio",
            "phone": "555-456-7890",
            "name": "Sarah Lee",
            "skills_expected": True,
            "missing_fields_expected": []
        }),
        ("Sample 6", SAMPLE_6, {
            "email": "karthik.subramanian@indiancompany.in",
            "phone": "+91 98765 43210",
            "name": "Karthik Subramanian",
            "skills_expected": True,
            "missing_fields_expected": ["education", "experience", "projects", "certifications", "linkedin", "github", "portfolio", "total_experience_years"]
        }),
        ("Sample 7", SAMPLE_7, {
            "email": "michael.chen@dev.io",
            "phone": "555-321-6547",
            "name": "Michael Chen",
            "skills_expected": False,
            "missing_fields_expected": ["skills"]
        }),
        ("Sample 8", SAMPLE_8, {
            "email": "david.kim@simpleemail.com",
            "phone": "555-654-3210",
            "name": "David Kim",
            "skills_expected": False,
            "missing_fields_expected": ["certifications", "projects", "skills"]
        }),
        ("Sample 9", SAMPLE_9, {
            "email": "emily.davis@consultant.com",
            "phone": "555-789-0123",
            "name": "Emily Davis",
            "skills_expected": False,
            "missing_fields_expected": ["skills"]
        }),
        ("Sample 10", SAMPLE_10, {
            "email": "lisa.wang@minimal.com",
            "phone": None,
            "name": "Lisa Wang",
            "skills_expected": True,
            "missing_fields_expected": ["education", "experience", "projects", "certifications", "phone", "linkedin", "github", "portfolio", "address", "total_experience_years"]
        }),
    ]

    results = {
        "email": {"passed": 0, "failed": 0},
        "phone": {"passed": 0, "failed": 0},
        "name": {"passed": 0, "failed": 0},
        "skills": {"passed": 0, "failed": 0},
        "missing_fields": {"passed": 0, "failed": 0},
    }

    failed_samples = []

    for sample_name, sample_text, expected in samples:
        with patch('app.parser.resume_parser.extract_text') as mock_extract:
            mock_extract.return_value = sample_text
            parsed = parse_resume("dummy_path")

        sample_failed = False
        sample_failures = []

        # Check email
        if parsed["email"] == expected["email"]:
            results["email"]["passed"] +=1
        else:
            results["email"]["failed"] +=1
            sample_failed = True
            sample_failures.append(f"email: expected {expected['email']}, got {parsed['email']}")

        # Check phone (handle cases where phone might be None)
        phone_ok = False
        if expected["phone"] is None:
            phone_ok = (parsed["phone"] is None)
        else:
            phone_ok = (parsed["phone"] == expected["phone"]) or (expected["phone"] in str(parsed["phone"])) or (str(parsed["phone"]) in expected["phone"])
        if phone_ok:
            results["phone"]["passed"] +=1
        else:
            results["phone"]["failed"] +=1
            sample_failed = True
            sample_failures.append(f"phone: expected {expected['phone']}, got {parsed['phone']}")

        # Check name
        if parsed["full_name"] == expected["name"]:
            results["name"]["passed"] +=1
        else:
            results["name"]["failed"] +=1
            sample_failed = True
            sample_failures.append(f"name: expected {expected['name']}, got {parsed['full_name']}")

        # Check skills
        has_skills = len(parsed["skills"]["technical"]) >0 or len(parsed["skills"]["soft"]) >0 or len(parsed["skills"]["languages"]) >0
        if has_skills == expected["skills_expected"]:
            results["skills"]["passed"] +=1
        else:
            results["skills"]["failed"] +=1
            sample_failed = True
            sample_failures.append(f"skills: expected {'present' if expected['skills_expected'] else 'missing'}, got {'present' if has_skills else 'missing'}")

        # Check missing_fields (just check presence of key fields)
        missing_ok = True
        for field in expected["missing_fields_expected"]:
            if field not in parsed["missing_fields"]:
                missing_ok = False
        if missing_ok:
            results["missing_fields"]["passed"] +=1
        else:
            results["missing_fields"]["failed"] +=1
            sample_failed = True
            sample_failures.append(f"missing_fields: mismatch")

        if sample_failed:
            failed_samples.append((sample_name, sample_failures))

    # Print report
    print("\nParser Accuracy Report")
    print("="*50)
    print(f"{'Field':<20} {'Passed':<8} {'Failed':<8} {'Accuracy':<10}")
    print("-"*50)

    total_passed = 0
    total_failed = 0

    for field, counts in results.items():
        passed = counts["passed"]
        failed = counts["failed"]
        total = passed + failed
        accuracy = (passed / total) * 100 if total >0 else 0
        print(f"{field:<20} {passed:<8} {failed:<8} {accuracy:.1f}%")
        total_passed += passed
        total_failed += failed

    print("-"*50)
    overall_total = total_passed + total_failed
    overall_accuracy = (total_passed / overall_total) *100 if overall_total>0 else 0
    print(f"{'Overall':<20} {total_passed:<8} {total_failed:<8} {overall_accuracy:.1f}%")
    print("="*50)

    if failed_samples:
        print("\nFailed Samples:")
        for sample_name, failures in failed_samples:
            print(f"\n- {sample_name}:")
            for failure in failures:
                print(f"  * {failure}")

    assert overall_accuracy >= 95.0, f"Overall accuracy {overall_accuracy:.1f}% below 95%"
    return overall_accuracy


if __name__ == "__main__":
    accuracy_report()
