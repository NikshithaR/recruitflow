# RecruitFlow Intelligence Engine

## Overview
RecruitFlow is an AI-powered resume parsing and analysis system designed to streamline the recruitment process by automatically extracting candidate information, analyzing profiles, and providing intelligent recommendations. Phase 1 includes core functionality for resume upload, parsing, database storage, and AI analysis using Google's Gemini API.

## Architecture Diagram
```
┌─────────────┐
│   Client    │───►
└─────────────┘
     │
     ▼
┌─────────────────────────────────┐
│   FastAPI Application          │
│  ┌───────────────────────────┐ │
│  │   API Routes              │ │
│  │  ┌──────┐ ┌───────┐      │ │
│  │  │Upload│ │Candidates│   │ │
│  │  └──────┘ └───────┘      │ │
│  └───────────────────────────┘ │
│  ┌───────────────────────────┐ │
│  │   Parser Engine           │ │
│  │  extract_name()          │ │
│  │  extract_email()         │ │
│  │  extract_skills()        │ │
│  └───────────────────────────┘ │
│  ┌───────────────────────────┐ │
│  │   AI Engine (Gemini)      │ │
│  └───────────────────────────┘ │
│  ┌───────────────────────────┐ │
│  │   Database Layer          │ │
│  │  SQLAlchemy + MySQL      │ │
│  └───────────────────────────┘ │
└─────────────────────────────────┘
```

## Tech Stack
| Layer               | Technology                          |
|---------------------|-------------------------------------|
| Web Framework       | FastAPI                             |
| Database            | MySQL (with SQLAlchemy ORM)        |
| AI Model            | Google Gemini 1.5 Flash             |
| Testing             | pytest                              |
| File Handling       | PyMuPDF, python-docx                |

## Prerequisites
- Python 3.11+
- MySQL Server 8.0+
- Google Cloud API Key (for Gemini)

## Installation

### Step 1: Clone the repository
```bash
git clone <repository-url>
cd recruitflow
```

### Step 2: Create a virtual environment
```bash
python -m venv .venv
source .venv/bin/activate  # On macOS/Linux
.venv\Scripts\activate     # On Windows
```

### Step 3: Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4: Configure environment variables
Copy `.env.example` to `.env` and fill in your credentials:
```bash
cp .env.example .env
```

Edit `.env` with your details:
```
DATABASE_URL=mysql+pymysql://user:password@localhost:3306/recruitflow
GEMINI_API_KEY=your_gemini_api_key_here
```

### Step 5: Create the database
```sql
CREATE DATABASE recruitflow;
```

### Step 6: Initialize the database
```bash
python -m app.database.init_db
```

### Step 7: Start the server
```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

## API Reference

### Base URL
All endpoints are prefixed with `/api/v1`

| Method | Endpoint                  | Description                                  |
|--------|---------------------------|----------------------------------------------|
| POST   | /upload                   | Upload and process multiple resumes          |
| GET    | /candidates               | List all candidates                          |
| GET    | /candidates/{id}          | Get details of a specific candidate          |
| DELETE | /candidates/{id}          | Delete a candidate (and all related data)    |
| GET    | /candidates/{id}/analysis | Get AI analysis for a candidate              |
| POST   | /candidates/{id}/reanalyze | Re-run AI analysis for an existing candidate |
| GET    | /stats                    | Get system statistics                        |
| GET    | /health                   | Health check endpoint                        |

### Request/Response Examples

#### Upload Resumes
```bash
curl -X POST "http://localhost:8000/api/v1/upload" \
  -F "files=@resume1.pdf" \
  -F "files=@resume2.pdf"
```

#### Get Candidates
```bash
curl "http://localhost:8000/api/v1/candidates"
```

## Running Tests

### Run all tests
```bash
pytest
```

### Run with coverage
```bash
pytest --cov=app --cov-report=term-missing
```

### Parser accuracy report
```bash
python scripts/accuracy_report.py
```

### Performance test
```bash
python scripts/perf_test.py
```

## Project Structure
```
recruitflow/
├── app/
│   ├── ai_engine/           # Gemini API integration and analysis
│   ├── database/            # Database models and CRUD operations
│   ├── middleware/          # Error handlers and middleware
│   ├── models/              # SQLAlchemy models
│   ├── parser/              # Resume parsing logic
│   ├── routes/              # API endpoints
│   └── utils/               # Helper functions and utilities
├── tests/                   # Test suite
│   ├── conftest.py          # Pytest fixtures
│   ├── test_parser.py       # Parser tests
│   ├── test_upload.py       # Upload endpoint tests
│   └── ...
├── scripts/                 # Helper scripts
├── docs/                    # Documentation
├── uploads/                 # Directory for uploaded resumes
├── main.py                  # FastAPI application entry point
├── requirements.txt         # Project dependencies
└── .env.example             # Environment variable template
```

## Error Codes Reference
| Status Code | Description                          |
|-------------|--------------------------------------|
| 200         | Success                              |
| 400         | Invalid file format                  |
| 404         | Candidate not found                  |
| 413         | File too large                       |
| 422         | Unprocessable entity                 |
| 500         | Internal server error                |
| 503         | Gemini API unavailable               |

## FR Coverage Summary
| FR ID  | Description                                  | Status   |
|--------|----------------------------------------------|----------|
| FR1    | Multiple file upload support                 | ✓ Done   |
| FR2    | PDF file acceptance                          | ✓ Done   |
| FR3    | DOCX file acceptance                         | ✓ Done   |
| FR4    | File type validation                         | ✓ Done   |
| FR5    | Unsupported file rejection                   | ✓ Done   |
| FR6    | Candidate name extraction                    | ✓ Done   |
| FR7    | Phone number extraction                      | ✓ Done   |
| FR8    | Email address extraction                     | ✓ Done   |
| FR9    | Education details extraction                 | ✓ Done   |
| FR10   | Certifications extraction                    | ✓ Done   |
| FR11   | Work experience extraction                   | ✓ Done   |
| FR12   | Projects extraction                          | ✓ Done   |
| FR13   | Skills extraction (tech, soft, languages)    | ✓ Done   |
| FR14   | Total experience years calculation           | ✓ Done   |
| FR15   | Missing fields identification                | ✓ Done   |
| FR16   | Parsed data sent to Gemini                   | ✓ Done   |
| FR17   | Candidate summary generated                  | ✓ Done   |
| FR18   | Domain identified                            | ✓ Done   |
| FR19   | Primary skillset identified                  | ✓ Done   |
| FR20   | Job roles recommended                        | ✓ Done   |
| FR21   | Suitability scores assigned                  | ✓ Done   |
| FR22   | AI insights generated                        | ✓ Done   |
| FR23   | Parsed data stored in database               | ✓ Done   |
| FR24   | AI analysis stored in database               | ✓ Done   |
| FR25   | Suitability scores stored                    | ✓ Done   |
| FR26   | Candidate records maintained                 | ✓ Done   |
| FR27   | Duplicate entries avoided                    | ✓ Done   |

## Known Limitations (Phase 1)
1. Only supports PDF and DOCX file formats
2. Parsing accuracy may vary for non-standard resume formats
3. Limited to English language resumes
4. No user authentication system
5. Basic analytics dashboard

## Phase 2 Roadmap
1. User authentication and role-based access control
2. Advanced analytics and reporting dashboard
3. Support for additional file formats (RTF, TXT, HTML)
4. Bulk candidate operations
5. Integration with ATS systems
6. Customizable AI analysis prompts
7. Multi-language resume support
8. Candidate comparison feature
