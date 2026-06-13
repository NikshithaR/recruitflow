import os
import uuid
import shutil
from fastapi import UploadFile

ALLOWED_EXTENSIONS = {".pdf", ".docx"}
ALLOWED_MIME_TYPES = {
    "application/pdf",
    "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
}

def is_valid_file(filename: str, content_type: str) -> bool:
    """
    Validates a file based on its extension and MIME type.
    Must be a PDF or DOCX file.
    """
    if not filename:
        return False
    ext = os.path.splitext(filename)[1].lower()
    return ext in ALLOWED_EXTENSIONS and content_type in ALLOWED_MIME_TYPES

def save_upload(file: UploadFile, upload_dir: str) -> str:
    """
    Saves an uploaded file to the specified directory with a UUID4 prefix.
    Returns the generated unique filename.
    """
    # Ensure directory exists
    os.makedirs(upload_dir, exist_ok=True)
    
    # Generate unique filename using UUID4 and clean basename of uploaded file
    unique_id = uuid.uuid4()
    original_basename = os.path.basename(file.filename)
    saved_filename = f"{unique_id}_{original_basename}"
    file_path = os.path.join(upload_dir, saved_filename)
    
    # Save the file using synchronous file operations
    file.file.seek(0)
    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)
        
    return saved_filename
