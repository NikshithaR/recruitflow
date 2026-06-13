import os
import re
import fitz  # PyMuPDF
import pdfplumber
from docx import Document
from app.utils.logger import logger


def clean_text(text: str) -> str:
    """
    Cleans extracted text:
    - Removes multiple consecutive newlines/spaces
    - Normalizes whitespace
    - Removes common header/footer patterns
    """
    # Remove multiple newlines/whitespace
    cleaned = re.sub(r"\n{3,}", "\n\n", text)  # Max 2 newlines
    cleaned = re.sub(r"[ \t]+", " ", cleaned)  # Replace multiple spaces/tabs with single space
    
    # Strip leading/trailing whitespace per line
    lines = [line.strip() for line in cleaned.splitlines()]
    # Remove empty lines
    lines = [line for line in lines if line]
    
    return "\n".join(lines)


def extract_text_from_pdf(filepath: str) -> str:
    """
    Extracts text from a PDF file using pdfplumber (primary) with PyMuPDF as fallback.
    Cleans text to remove noise, logs warnings for low yields.
    """
    raw_text = ""
    
    # Primary: pdfplumber for better structured extraction
    try:
        with pdfplumber.open(filepath) as pdf:
            pages_text = []
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    pages_text.append(page_text)
            raw_text = "\n".join(pages_text)
    except Exception as e:
        logger.warning(f"pdfplumber extraction failed for {filepath}: {e}")
    
    # Fallback: PyMuPDF if pdfplumber's yield is low
    if len(raw_text.strip()) < 100:
        logger.info(f"Low text yield from pdfplumber for {filepath}, trying PyMuPDF...")
        try:
            doc = fitz.open(filepath)
            fitz_pages = []
            for page in doc:
                page_text = page.get_text()
                if page_text:
                    fitz_pages.append(page_text)
            raw_text = "\n".join(fitz_pages)
        except Exception as e:
            logger.warning(f"PyMuPDF extraction failed for {filepath}: {e}")
    
    # Clean and return
    cleaned = clean_text(raw_text)
    if len(cleaned) < 100:
        logger.warning(f"Low text yield for {filepath} (cleaned) — may be scanned")
    return cleaned


def extract_text_from_docx(filepath: str) -> str:
    """
    Extracts text from DOCX with paragraph and table support, cleaned for readability.
    """
    text_parts = []
    try:
        doc = Document(filepath)
        
        # Extract paragraph text (preserve line breaks)
        for para in doc.paragraphs:
            if para.text.strip():
                text_parts.append(para.text.strip())
        
        # Extract table text with better formatting
        for table in doc.tables:
            for row in table.rows:
                row_cells = []
                for cell in row.cells:
                    cell_text = cell.text.strip()
                    # Avoid duplicate cell text (from merged cells)
                    if cell_text and (not row_cells or cell_text not in row_cells):
                        row_cells.append(cell_text)
                if row_cells:
                    text_parts.append(" | ".join(row_cells))
    
    except Exception as e:
        logger.warning(f"python-docx extraction failed for {filepath}: {e}")
    
    return clean_text("\n".join(text_parts))


def extract_text(filepath: str) -> str:
    """
    Extract and clean text from supported files (PDF/DOCX).
    """
    _, ext = os.path.splitext(filepath)
    ext = ext.lower()
    
    if ext == ".pdf":
        return extract_text_from_pdf(filepath)
    elif ext == ".docx":
        return extract_text_from_docx(filepath)
    else:
        raise ValueError(f"Unsupported file format: {ext}")
