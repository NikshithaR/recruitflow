import re
from datetime import datetime
from app.parser.text_extractor import extract_text
from app.utils.parser_utils import clean_text, find_section

MONTHS_MAP = {
    "jan": 1, "january": 1,
    "feb": 2, "february": 2,
    "mar": 3, "march": 3,
    "apr": 4, "april": 4,
    "may": 5,
    "jun": 6, "june": 6,
    "jul": 7, "july": 7,
    "aug": 8, "august": 8,
    "sep": 9, "september": 9,
    "oct": 10, "october": 10,
    "nov": 11, "november": 11,
    "dec": 12, "december": 12
}

TECHNICAL_KEYWORDS = [
    "python", "javascript", "typescript", "java", "c\\+\\+", "c#", "golang", "go", "rust", "ruby", "php", "html", "css",
    "fastapi", "flask", "django", "react", "angular", "vue", "next\\.js", "node", "express", "spring", "laravel",
    "mysql", "postgresql", "postgres", "mongodb", "redis", "sqlite", "oracle", "mariadb", "sql", "nosql",
    "git", "docker", "kubernetes", "aws", "gcp", "azure", "jenkins", "terraform", "ansible", "linux", "unix",
    "machine learning", "deep learning", "nlp", "artificial intelligence", "ai", "datascience", "pandas", "numpy",
    "scikit-learn", "tensorflow", "pytorch", "keras", "opencv", "pymupdf", "pdfplumber", "sqlalchemy", "orm"
]

SOFT_KEYWORDS = [
    "communication", "leadership", "teamwork", "collaboration", "problem solving", "problem-solving",
    "critical thinking", "creativity", "adaptability", "flexibility", "time management", "organization",
    "conflict resolution", "interpersonal", "active listening", "empathy", "patience", "work ethic",
    "emotional intelligence", "decision making", "decision-making", "public speaking", "negotiation"
]

LANGUAGE_KEYWORDS = [
    "english", "tamil", "spanish", "french", "german", "hindi", "mandarin", "japanese", "russian",
    "portuguese", "telugu", "malayalam", "kannada", "bengali", "gujarati", "marathi", "punjabi", "chinese"
]

DISPLAY_MAP = {
    "python": "Python",
    "javascript": "JavaScript",
    "typescript": "TypeScript",
    "java": "Java",
    "c++": "C++",
    "c#": "C#",
    "golang": "Golang",
    "go": "Go",
    "rust": "Rust",
    "ruby": "Ruby",
    "php": "PHP",
    "html": "HTML",
    "css": "CSS",
    "fastapi": "FastAPI",
    "flask": "Flask",
    "django": "Django",
    "react": "React",
    "angular": "Angular",
    "vue": "Vue",
    "next.js": "Next.js",
    "node": "Node.js",
    "express": "Express",
    "spring": "Spring",
    "laravel": "Laravel",
    "mysql": "MySQL",
    "postgresql": "PostgreSQL",
    "postgres": "PostgreSQL",
    "mongodb": "MongoDB",
    "redis": "Redis",
    "sqlite": "SQLite",
    "sql": "SQL",
    "git": "Git",
    "docker": "Docker",
    "kubernetes": "Kubernetes",
    "aws": "AWS",
    "gcp": "GCP",
    "azure": "Azure",
    "jenkins": "Jenkins",
    "sqlalchemy": "SQLAlchemy",
    "pymupdf": "PyMuPDF",
    "pdfplumber": "pdfplumber",
    "machine learning": "Machine Learning",
    "deep learning": "Deep Learning",
    "nlp": "NLP",
    "english": "English",
    "tamil": "Tamil",
    "spanish": "Spanish",
    "french": "French",
    "german": "German",
    "hindi": "Hindi",
    "telugu": "Telugu",
    "malayalam": "Malayalam",
    "kannada": "Kannada"
}

def extract_name(text: str) -> str | None:
    """
    FR-6: Extracts candidate name by finding the first non-email, non-URL capitalized line.
    """
    if not text:
        return None
    lines = text.split("\n")
    email_regex = r'[\w\.-]+@[\w\.-]+\.\w+'
    url_regex = r'(https?://\S+|www\.\S+)'
    phone_regex = r'\+?[\d\-\(\)\s]{9,18}'
    role_keywords = ['engineer', 'developer', 'analyst', 'manager', 'consultant', 'intern',
                     'architect', 'lead', 'specialist', 'administrator', 'programmer',
                     'designer', 'scientist', 'director', 'vp', 'president']
    section_headers = ['education', 'experience', 'work history', 'employment', 'skills',
                       'projects', 'certifications', 'awards', 'summary', 'objective',
                       'publications', 'languages', 'activities', 'interests', 'contact',
                       'personal profile', 'technical skills', 'professional experience',
                       'professional summary', 'about me', 'hobbies', 'links']
    
    for line in lines[:15]:  # Look closely at headers
        line_clean = line.strip()
        if not line_clean:
            continue
        if re.search(email_regex, line_clean):
            continue
        if re.search(url_regex, line_clean):
            continue
        if re.search(phone_regex, line_clean):
            continue
            
        line_lower = line_clean.lower()
        # Skip lines that look like job titles
        is_role = any(rk in line_lower for rk in role_keywords)
        if is_role:
            continue
        # Skip section headers
        is_section = any(sh in line_lower for sh in section_headers)
        if is_section:
            continue
            
        words = line_clean.split()
        if 1 <= len(words) <= 4:
            # Check if all alphabetic words start with an uppercase letter
            is_capitalized = all(w[0].isupper() for w in words if w and w[0].isalpha())
            if is_capitalized:
                return line_clean
    return None

def extract_email(text: str) -> str | None:
    """
    FR-8: Extracts candidate email address using standard regex.
    """
    if not text:
        return None
    match = re.search(r'\b[\w\.-]+@[\w\.-]+\.[a-zA-Z]{2,6}\b', text)
    return match.group(0) if match else None

def extract_phone(text: str) -> str | None:
    """
    FR-7: Extracts candidate phone number including country codes, spaces, dashes, brackets.
    """
    if not text:
        return None
    
    # Clean phone pattern matching sequences of digits, spaces, parentheses, hyphens, and plus signs
    # This correctly processes +91 98765 43210 before 123-456-7890 by matching left-to-right
    pattern = r'\+?[\d\-\(\)\s]{9,18}'
    matches = re.finditer(pattern, text)
    for m in matches:
        val = m.group(0).strip()
        # Count only digits to verify it's a real phone number (between 10 and 15 digits)
        digits = re.sub(r'\D', '', val)
        if 10 <= len(digits) <= 15:
            if "\n" not in val:  # Ensure it doesn't span multiple lines
                return val
    return None

def extract_linkedin(text: str) -> str | None:
    """
    Extracts LinkedIn URL profile link.
    """
    if not text:
        return None
    match = re.search(r'(https?://)?(www\.)?linkedin\.com/in/[\w\-]+/?', text, re.IGNORECASE)
    return match.group(0).strip() if match else None

def extract_github(text: str) -> str | None:
    """
    Extracts GitHub URL profile link.
    """
    if not text:
        return None
    match = re.search(r'(https?://)?(www\.)?github\.com/[\w\-]+/?', text, re.IGNORECASE)
    return match.group(0).strip() if match else None

def extract_portfolio(text: str) -> str | None:
    """
    Extracts other URLs that are not LinkedIn or GitHub links (personal websites, portfolios).
    Handles standalone domains, www. prefix, and http(s):// protocols.
    """
    if not text:
        return None
    # URL pattern that matches http(s)://, www., or standard domains not preceded by @ (to avoid email domains)
    url_pattern = r'\b(?:https?://|www\.)[a-zA-Z0-9\.-]+\.[a-zA-Z]{2,6}(?:/[^\s]*)?|(?<!@)\b[a-zA-Z0-9\.-]+\.(?:com|org|net|io|me|co|info|dev)\b(?:/[^\s]*)?'
    matches = re.finditer(url_pattern, text, re.IGNORECASE)
    for m in matches:
        url = m.group(0).strip()
        # Strip trailing punctuation
        url = re.sub(r'[.,;:\)\]]$', '', url)
        url_lower = url.lower()
        if "linkedin.com" not in url_lower and "github.com" not in url_lower:
            if "@" not in url:
                return url
    return None

def extract_address(text: str) -> str | None:
    """
    Heuristically extracts address/location lines.
    """
    if not text:
        return None
    lines = text.split("\n")
    address_indicators = [
        r'\b(?:road|street|st|ave|avenue|drive|lane|ln|court|ct|boulevard|blvd)\b',
        r'\b(?:apartment|apt|suite|ste|building|bldg|floor|flr)\b',
        r'\b(?:pincode|pin code|zipcode|zip code|zip)\b',
        r'\b\d{5,6}\b',
        r'\b(?:india|usa|uk|canada|california|new york|texas|london|mumbai|delhi|bangalore|pune|chennai|hyderabad)\b'
    ]
    
    for line in lines:
        line_clean = line.strip()
        if len(line_clean) < 10 or len(line_clean) > 120:
            continue
        if "@" in line_clean or "linkedin.com" in line_clean or "github.com" in line_clean:
            continue
            
        score = 0
        for indicator in address_indicators:
            if re.search(indicator, line_clean, re.IGNORECASE):
                score += 1
        if "," in line_clean:
            score += 1
            
        if score >= 2:
            return line_clean
    return None

def extract_education(text: str) -> list[dict]:
    """
    FR-9: Extracts education details {degree, institution, year, cgpa}.
    """
    edu_text = find_section(text, ["education", "academic", "study", "qualification"]) or text
    lines = edu_text.split("\n")
    education_entries = []
    
    degrees_patterns = [
        (r'\bB\.?Tech(?:\.|\b)', "Bachelor of Technology"),
        (r'\bB\.?E\.?(?:\.|\b)', "Bachelor of Engineering"),
        (r'\bM\.?Tech(?:\.|\b)', "Master of Technology"),
        (r'\bM\.?E\.?(?:\.|\b)', "Master of Engineering"),
        (r'\bB\.?S(?:\.|\b)', "Bachelor of Science"),
        (r'\bM\.?S(?:\.|\b)', "Master of Science"),
        (r'\bPh\.?D\.?\b', "Ph.D."),
        (r'\bM\.?B\.?A\.?\b', "Master of Business Administration"),
        (r'\bB\.?B\.?A\.?\b', "Bachelor of Business Administration"),
        (r'\bB\.?C\.?A\.?\b', "Bachelor of Computer Applications"),
        (r'\bM\.?C\.?A\.?\b', "Master of Computer Applications"),
        (r'\bBachelor\s+of\s+[\w\s]+', None),
        (r'\bMaster\s+of\s+[\w\s]+', None),
        (r'\bHigh\s+School\b', "High School"),
        (r'\bMatriculation\b', "Matriculation")
    ]
    
    current_entry = None
    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue
            
        matched_degree = None
        for pattern, standard_name in degrees_patterns:
            match = re.search(pattern, line_clean, re.IGNORECASE)
            if match:
                matched_degree = standard_name or match.group(0).strip()
                break
                
        if matched_degree:
            if current_entry:
                education_entries.append(current_entry)
            current_entry = {
                "degree": matched_degree,
                "institution": "Unknown",
                "year": None,
                "cgpa": None
            }
            
            inst_match = re.search(r'(?:at|from|,\s*)([^,.\n]*(?:university|college|institute|school|iit|nit|bits|academy)[\w\s]*)', line_clean, re.IGNORECASE)
            if inst_match:
                current_entry["institution"] = inst_match.group(1).strip()
                
        if current_entry:
            # Check for year
            year_matches = re.findall(r'\b(20\d{2}|19\d{2})\b', line_clean)
            if year_matches:
                current_entry["year"] = int(year_matches[0])
                
            # Check for CGPA
            cgpa_match = re.search(r'\b(?:cgpa|gpa)[:\s]*(\d\.\d{1,2}(?:\s*/\s*\d{1,2})?|\d{1,2}(?:\.\d{1,2})?)\b', line_clean, re.IGNORECASE)
            if cgpa_match:
                try:
                    current_entry["cgpa"] = float(cgpa_match.group(1).split("/")[0].strip())
                except:
                    pass
            else:
                percent_match = re.search(r'\b(\d{2}(?:\.\d{1,2})?)\s*%', line_clean)
                if percent_match:
                    try:
                        current_entry["cgpa"] = float(percent_match.group(1))
                      # Leave percentage as-is for display
                    except:
                        pass
                else:
                    float_match = re.search(r'\b([0-9]\.[0-9]{1,2})\b', line_clean)
                    if float_match:
                        try:
                            current_entry["cgpa"] = float(float_match.group(1))
                        except:
                            pass
                            
            if current_entry["institution"] == "Unknown":
                inst_match = re.search(r'([^,.\n]*(?:university|college|institute|school|iit|nit|bits|academy)[\w\s]*)', line_clean, re.IGNORECASE)
                if inst_match:
                    current_entry["institution"] = inst_match.group(1).strip()
                    
    if current_entry:
        education_entries.append(current_entry)
        
    return education_entries

def extract_experience(text: str) -> list[dict]:
    """
    FR-11: Extracts experience details {company_name, role, duration, description}.
    """
    exp_text = find_section(text, ["experience", "work history", "employment"]) or text
    lines = exp_text.split("\n")
    experience_entries = []
    current_entry = None
    
    role_keywords = [
        'engineer', 'developer', 'analyst', 'manager', 'consultant', 'intern',
        'architect', 'lead', 'specialist', 'administrator', 'programmer'
    ]
    
    date_range_pattern = r'\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|january|february|march|april|june|july|august|september|october|november|december)?\s*\d{4}\s*[-–—to\s]+\s*(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|january|february|march|april|june|july|august|september|october|november|december)?\s*(?:\d{4}|present|current)\b'
    
    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue
            
        is_role = any(re.search(r'\b' + re.escape(rk) + r'\b', line_clean, re.IGNORECASE) for rk in role_keywords)
        has_date = re.search(date_range_pattern, line_clean, re.IGNORECASE)
        
        if is_role:
            if current_entry:
                experience_entries.append(current_entry)
                
            role_name = line_clean
            company_name = "Unknown"
            duration_str = ""
            
            if has_date:
                duration_str = has_date.group(0)
                role_name = line_clean.replace(duration_str, "").strip(" ,-|–—")
                
            company_match = re.search(r'(?:at|for|,\s*)([A-Z][\w\s&]+(?:\bInc\b|\bLtd\b|\bCorp\b|\bTechnologies\b|\bSolutions\b|\bLabs\b)?)', role_name)
            if company_match:
                company_name = company_match.group(1).strip()
                role_name = role_name.replace(company_match.group(0), "").strip(" ,-|–—")
            else:
                parts = re.split(r'[-–—|,\t]', role_name)
                if len(parts) > 1:
                    p0 = parts[0].strip()
                    p1 = parts[1].strip()
                    p1_is_role = any(re.search(r'\b' + re.escape(rk) + r'\b', p1, re.IGNORECASE) for rk in role_keywords)
                    if p1_is_role:
                        role_name = p1
                        company_name = p0
                    else:
                        role_name = p0
                        company_name = p1
                        
            current_entry = {
                "company_name": company_name or "Unknown Company",
                "role": role_name or "Software Engineer",
                "duration": duration_str or "N/A",
                "description": ""
            }
        elif has_date and current_entry and current_entry["duration"] in ["N/A", ""]:
            current_entry["duration"] = has_date.group(0)
            remaining = line_clean.replace(has_date.group(0), "").strip(" ,-|–—")
            if remaining:
                if current_entry["description"]:
                    current_entry["description"] += "\n" + remaining
                else:
                    current_entry["description"] = remaining
        elif has_date:
            if current_entry:
                experience_entries.append(current_entry)
            current_entry = {
                "company_name": "Unknown Company",
                "role": "Software Engineer",
                "duration": has_date.group(0),
                "description": line_clean.replace(has_date.group(0), "").strip(" ,-|–—")
            }
        elif current_entry:
            if current_entry["description"]:
                current_entry["description"] += "\n" + line_clean
            else:
                current_entry["description"] = line_clean
                
    if current_entry:
        experience_entries.append(current_entry)
        
    return experience_entries

def extract_projects(text: str) -> list[dict]:
    """
    FR-12: Extracts personal/academic projects {title, description}.
    """
    proj_text = find_section(text, ["projects", "personal projects", "academic projects", "key projects"])
    if not proj_text:
        return []
        
    lines = proj_text.split("\n")
    project_entries = []
    current_entry = None
    
    for line in lines:
        line_clean = line.strip()
        if not line_clean:
            continue
            
        # Guess title if it's short and doesn't start with bullet characters
        is_title = len(line_clean) < 60 and not line_clean.startswith("-") and not line_clean.startswith("•") and not line_clean.startswith("*")
        
        if is_title:
            if current_entry:
                project_entries.append(current_entry)
            title = re.split(r'[-–—|:]', line_clean)[0].strip()
            current_entry = {
                "title": title,
                "description": line_clean
            }
        elif current_entry:
            current_entry["description"] += "\n" + line_clean
            
    if current_entry:
        project_entries.append(current_entry)
        
    return project_entries

def extract_certifications(text: str) -> list[str]:
    """
    FR-10: Extracts certifications as a list of strings.
    """
    cert_text = find_section(text, ["certifications", "licenses", "courses", "credentials"])
    if not cert_text:
        return []
        
    certs = []
    for line in cert_text.split("\n"):
        line_clean = line.strip(" -•*")
        if line_clean and len(line_clean) < 100:
            if line_clean.lower() in ["certifications", "licenses", "courses", "credentials"]:
                continue
            certs.append(line_clean)
    return certs

def extract_skills(text: str) -> dict:
    """
    FR-13: Categorizes skills into technical, soft, and languages lists.
    """
    tech_found = set()
    soft_found = set()
    lang_found = set()
    
    text_lower = text.lower()
    
    for kw in TECHNICAL_KEYWORDS:
        kw_pattern = r'c\+\+' if kw == "c\\+\\+" else r'\b' + kw + r'\b'
        if re.search(kw_pattern, text_lower):
            display_name = DISPLAY_MAP.get(kw.replace("\\", ""), kw.replace("\\", "").title())
            tech_found.add(display_name)
            
    for kw in SOFT_KEYWORDS:
        if re.search(r'\b' + re.escape(kw) + r'\b', text_lower):
            display_name = DISPLAY_MAP.get(kw, kw.title())
            soft_found.add(display_name)
            
    for kw in LANGUAGE_KEYWORDS:
        if re.search(r'\b' + re.escape(kw) + r'\b', text_lower):
            display_name = DISPLAY_MAP.get(kw, kw.title())
            lang_found.add(display_name)
            
    return {
        "technical": sorted(list(tech_found)),
        "soft": sorted(list(soft_found)),
        "languages": sorted(list(lang_found))
    }

def parse_date(date_str: str, default_month=1):
    ds = date_str.strip().lower()
    if not ds or ds in ["present", "current", "now"]:
        now = datetime.now()
        return now.year, now.month
        
    year_match = re.search(r'\b(20\d{2}|19\d{2})\b', ds)
    if not year_match:
        two_digit_match = re.search(r'\b(\d{2})[-/](\d{2})\b', ds)
        if two_digit_match:
            m = int(two_digit_match.group(1))
            y = int(two_digit_match.group(2)) + 2000
            return y, m
        return None
        
    year = int(year_match.group(1))
    month = default_month
    
    for m_name, m_val in MONTHS_MAP.items():
        if m_name in ds:
            month = m_val
            break
            
    num_month_match = re.search(r'\b(0?[1-9]|1[0-2])[-/]\d{4}\b', ds)
    if num_month_match:
        month = int(num_month_match.group(1))
        
    return year, month

def extract_total_experience_years(text: str) -> float | None:
    """
    FR-14: Sums work experience durations and returns total years as float.
    """
    exp_text = find_section(text, ["experience", "work history", "employment"]) or text
    
    pattern = r'\b((?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|january|february|march|april|june|july|august|september|october|november|december|0?[1-9]|1[0-2])[-/.,\s]*(?:20\d{2}|19\d{2})|\b(?:20\d{2}|19\d{2}))\s*[-–—to\s]+\s*((?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|january|february|march|april|june|july|august|september|october|november|december|0?[1-9]|1[0-2])[-/.,\s]*(?:20\d{2}|19\d{2})|\b(?:20\d{2}|19\d{2})|\bpresent\b|\bcurrent\b)'
    matches = re.findall(pattern, exp_text, re.IGNORECASE)
    
    total_months = 0
    for start_str, end_str in matches:
        start_info = parse_date(start_str, default_month=1)
        end_info = parse_date(end_str, default_month=12)
        
        if start_info and end_info:
            start_year, start_month = start_info
            end_year, end_month = end_info
            months = (end_year - start_year) * 12 + (end_month - start_month) + 1
            if months > 0:
                total_months += months
                
    if total_months == 0:
        return None
    return round(total_months / 12.0, 1)

def parse_resume(filepath: str) -> dict:
    """
    Loads text, extracts all structured resume fields, identifies missing fields,
    and returns a structured data dictionary.
    """
    raw_text = extract_text(filepath)
    cleaned = clean_text(raw_text)
    
    parsed = {
        "full_name": extract_name(cleaned),
        "email": extract_email(cleaned),
        "phone": extract_phone(cleaned),
        "linkedin": extract_linkedin(cleaned),
        "github": extract_github(cleaned),
        "portfolio": extract_portfolio(cleaned),
        "address": extract_address(cleaned),
        "education": extract_education(cleaned),
        "experience": extract_experience(cleaned),
        "projects": extract_projects(cleaned),
        "certifications": extract_certifications(cleaned),
        "skills": extract_skills(cleaned),
        "total_experience_years": extract_total_experience_years(cleaned)
    }
    
    # FR-15: Populate missing fields
    missing_fields = []
    fields_to_check = [
        "full_name", "email", "phone", "linkedin", "github", "portfolio", "address",
        "education", "experience", "projects", "certifications", "skills", "total_experience_years"
    ]
    
    for field in fields_to_check:
        val = parsed[field]
        if val is None:
            missing_fields.append(field)
        elif isinstance(val, list) and len(val) == 0:
            missing_fields.append(field)
        elif isinstance(val, dict):
            # Check if all lists within skill dictionary are empty
            all_empty = all(isinstance(v, list) and len(v) == 0 for v in val.values())
            if all_empty:
                missing_fields.append(field)
                
    parsed["missing_fields"] = missing_fields
    return parsed
