import re
import unicodedata

def clean_text(text: str) -> str:
    """
    Normalizes text by removing null bytes, normalizing unicode,
    and collapsing multiple spaces/newlines.
    """
    if not text:
        return ""
    # Remove null bytes
    text = text.replace("\x00", "")
    # Normalize unicode (compatibility composition)
    text = unicodedata.normalize("NFKC", text)
    # Replace multiple tabs/spaces with a single space
    text = re.sub(r'[ \t]+', ' ', text)
    # Collapse multiple consecutive newlines (maintaining at most 2 newlines for structure)
    text = re.sub(r'\n\s*\n', '\n\n', text)
    return text.strip()

def find_section(text: str, keywords: list[str]) -> str | None:
    """
    Finds a section of text under a heading defined by the keywords.
    Captures text starting from the matched heading until the next heading.
    """
    if not text:
        return None
        
    lines = text.split("\n")
    start_idx = -1
    
    # Normalize keywords for case-insensitive matches
    target_keywords = [kw.lower().strip() for kw in keywords]
    
    for i, line in enumerate(lines):
        clean_line = line.strip().lower()
        if len(clean_line) < 50:  # Headings are generally short
            # Look for keyword matches with word boundaries
            for kw in target_keywords:
                if re.search(r'\b' + re.escape(kw) + r'\b', clean_line):
                    start_idx = i
                    break
            if start_idx != -1:
                break
                
    if start_idx == -1:
        return None
        
    # Standard section headings that mark the end of the current section
    all_headers = [
        "education", "experience", "work history", "employment", "academic",
        "skills", "projects", "certifications", "awards", "summary",
        "objective", "publications", "languages", "activities", "interests",
        "contact", "personal profile", "technical skills", "professional experience",
        "professional summary", "about me", "hobbies"
    ]
    
    section_lines = []
    # Collect lines from the start index forward
    for i, line in enumerate(lines[start_idx:]):
        clean_line = line.strip().lower()
        # If we have collected the header and some content, check if a new header is hit
        if len(section_lines) > 1 and len(clean_line) < 50:
            is_new_header = False
            for header in all_headers:
                # Make sure we don't match our own keywords to stop immediately
                if header in clean_line and not any(kw in clean_line for kw in target_keywords):
                    if re.search(r'\b' + re.escape(header) + r'\b', clean_line):
                        is_new_header = True
                        break
            if is_new_header:
                break
        section_lines.append(line)
        
    return "\n".join(section_lines).strip()
