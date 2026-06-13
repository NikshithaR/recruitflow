import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import json
from dotenv import load_dotenv
from app.ai_engine.analyzer import analyze_candidate

# Load environment variables
load_dotenv()

# Sample parsed resume data
sample_parsed = {
    "full_name": "Leo Kumar",
    "email": "leo@email.com",
    "skills": {
        "technical": ["Python", "FastAPI"],
        "soft": ["Leadership"],
        "languages": ["English"]
    },
    "experience": [
        {
            "company_name": "TechCorp",
            "role": "Backend Dev",
            "duration": "2 years"
        }
    ],
    "education": [
        {
            "degree": "B.Tech",
            "institution": "NUS",
            "year": "2024",
            "cgpa": "3.8"
        }
    ],
    "total_experience_years": 2.0,
    "certifications": ["AWS Cloud Practitioner"]
}

def main():
    print("Testing Gemini AI Analysis...")
    print("Sample Candidate:", sample_parsed["full_name"])
    print("="*60)
    
    try:
        analysis = analyze_candidate(sample_parsed)
        print("\nAI Analysis Result:")
        print("-"*60)
        print(json.dumps(analysis, indent=2))
        print("\n✅ Success!")
    except Exception as e:
        print("\n❌ Error:", str(e))
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
