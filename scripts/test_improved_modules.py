
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.parser.text_extractor import clean_text, extract_text
from app.ai_engine.scoring_engine import (
    get_canonical_skill,
    skill_match_score,
    detect_primary_domain,
    rank_all_roles
)
from app.ai_engine.role_knowledge_base import ROLE_KNOWLEDGE_BASE


def test_text_cleaning():
    print("--- Testing Text Cleaning ---")
    raw = "  Hello   world  \n\n\n  This is a test  "
    cleaned = clean_text(raw)
    print("Raw:", repr(raw))
    print("Cleaned:", repr(cleaned))
    assert "Hello world" in cleaned
    assert "\n\n\n" not in cleaned
    print("✅ Text cleaning works!\n")


def test_skill_synonyms():
    print("--- Testing Skill Synonyms ---")
    test_skills = ["python3", "react.js", "aws", "typescript"]
    for skill in test_skills:
        canonical = get_canonical_skill(skill)
        print(f"{skill:15} → {canonical}")
    
    # Test skill match score with synonyms
    python_role = ROLE_KNOWLEDGE_BASE["Python Developer"]
    score, matched, missing = skill_match_score(["Python 3.x", "Fast API"], python_role)
    print(f"\nPython Dev match score with synonyms: {score}")
    print(f"Matched skills: {matched}")
    assert "Python" in matched
    print("✅ Skill synonyms work!\n")


def test_role_ranking():
    print("--- Testing Role Ranking ---")
    candidate = {
        "skills": {
            "technical": ["Python3", "Django", "SQL", "React", "FastAPI"]
        },
        "experience": [
            {"role": "Junior Developer", "company_name": "Tech Corp", "description": "Worked on web apps using Python and Django"}
        ],
        "total_experience_years": 2
    }
    ranked = rank_all_roles(candidate)
    print(f"Top recommended roles for this candidate:")
    for i, r in enumerate(ranked[:3], 1):
        print(f"{i}. {r['role']}: {r['composite_score']}/100")
        print(f"   Breakdown: {r['breakdown']}")
    assert len(ranked) > 0
    print("✅ Role ranking works!\n")


if __name__ == "__main__":
    print("Testing improved modules...\n")
    test_text_cleaning()
    test_skill_synonyms()
    test_role_ranking()
    print("🎉 All manual tests passed!")
