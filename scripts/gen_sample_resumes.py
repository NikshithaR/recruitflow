#!/usr/bin/env python3
"""
Day 6 — Task 5: Generates 20 minimal resume files (txt renamed to pdf) for testing.
Creates a 'sample_resumes/' directory with fake resumes.
"""
import os

def generate_sample_resumes(output_dir="sample_resumes"):
    os.makedirs(output_dir, exist_ok=True)
    
    # Sample data for 20 candidates
    candidates = [
        {"name": "Alice Smith", "email": "alice.smith@example.com"},
        {"name": "Bob Johnson", "email": "bob.johnson@example.com"},
        {"name": "Charlie Brown", "email": "charlie.brown@example.com"},
        {"name": "Diana Prince", "email": "diana.prince@example.com"},
        {"name": "Eve Davis", "email": "eve.davis@example.com"},
        {"name": "Frank Miller", "email": "frank.miller@example.com"},
        {"name": "Grace Lee", "email": "grace.lee@example.com"},
        {"name": "Henry Wilson", "email": "henry.wilson@example.com"},
        {"name": "Ivy Taylor", "email": "ivy.taylor@example.com"},
        {"name": "Jack Anderson", "email": "jack.anderson@example.com"},
        {"name": "Kate Thomas", "email": "kate.thomas@example.com"},
        {"name": "Liam Jackson", "email": "liam.jackson@example.com"},
        {"name": "Mia White", "email": "mia.white@example.com"},
        {"name": "Noah Harris", "email": "noah.harris@example.com"},
        {"name": "Olivia Martin", "email": "olivia.martin@example.com"},
        {"name": "Paul Thompson", "email": "paul.thompson@example.com"},
        {"name": "Quinn Garcia", "email": "quinn.garcia@example.com"},
        {"name": "Rachel Martinez", "email": "rachel.martinez@example.com"},
        {"name": "Sam Robinson", "email": "sam.robinson@example.com"},
        {"name": "Tina Clark", "email": "tina.clark@example.com"},
    ]
    
    for i, candidate in enumerate(candidates, start=1):
        filename = os.path.join(output_dir, f"resume_{i:02d}.pdf")
        content = f"""
Name: {candidate['name']}
Email: {candidate['email']}
Phone: (555) 123-4567
Address: 123 Main St, Anytown, USA

Education:
- Bachelor of Science in Computer Science, University of Example, 2020, 3.8

Experience:
- Software Engineer, TechCorp, 2020-2024, Developed web applications using Python and React.

Skills:
- Technical: Python, JavaScript, React, SQL
- Soft: Communication, Teamwork
- Languages: English
"""
        with open(filename, "w") as f:
            f.write(content)
        print(f"Generated {filename}")
    
    print(f"\nSuccessfully generated {len(candidates)} sample resumes in {output_dir}/")

if __name__ == "__main__":
    generate_sample_resumes()
