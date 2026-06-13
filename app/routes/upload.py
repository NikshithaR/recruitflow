import os
import time
from fastapi import APIRouter, UploadFile, File, HTTPException, status, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.orm import Session
from app.utils.file_utils import is_valid_file, save_upload
from app.database.connection import get_db
from app.utils.pipeline import process_single_resume
from app.utils.logger import logger

router = APIRouter(
    prefix="/upload",
    tags=["Upload"],
)

UPLOAD_DIR = "uploads"
MAX_FILE_SIZE = 5 * 1024 * 1024  # 5MB

# Create uploads directory if it doesn't exist
os.makedirs(UPLOAD_DIR, exist_ok=True)

@router.post("")
async def upload_files(
    files: list[UploadFile] = File(...),
    db: Session = Depends(get_db)
):
    """
    POST /api/v1/upload
    Ingests, validates, and processes a batch of resume uploads.
    Runs each file through an isolated pipeline. One resume's failure
    will not interrupt processing of other resumes in the batch.
    """
    batch_start_time = time.time()
    
    if not files or len(files) == 0:
        raise HTTPException(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            detail="No files uploaded"
        )

    accepted = []
    rejected = []
    
    duplicates_count = 0
    ai_success_count = 0
    ai_skipped_count = 0

    for file in files:
        filename = file.filename or "unnamed_file"
        file_start_time = time.time()

        # 1. Size Check
        file.file.seek(0, 2)
        file_size = file.file.tell()
        file.file.seek(0)

        if file_size > MAX_FILE_SIZE:
            rejected.append({
                "filename": filename,
                "reason": "File too large (max 5MB)"
            })
            continue

        # 2. Format Validation
        if not is_valid_file(filename, file.content_type):
            rejected.append({
                "filename": filename,
                "reason": "Unsupported file type"
            })
            continue

        # 3. Save file and run through the pipeline
        try:
            saved_name = save_upload(file, UPLOAD_DIR)
            saved_filepath = os.path.join(UPLOAD_DIR, saved_name)
            
            # Execute pipeline
            result = await process_single_resume(saved_filepath, filename, db)
            
            if result["error"]:
                rejected.append({
                    "filename": filename,
                    "reason": result["error"]
                })
            else:
                accepted.append({
                    "saved_as": result["saved_as"],
                    "candidate_id": result["candidate_id"],
                    "status": result["status"],
                    "processing_time_ms": result["processing_time_ms"],
                    "ai_analysis": result["ai_analysis"]
                })
                
                # Update counters
                if result["status"] == "duplicate":
                    duplicates_count += 1
                    
                if result["ai_analysis"] is not None:
                    ai_success_count += 1
                else:
                    ai_skipped_count += 1
                    
        except Exception as e:
            logger.error(f"Unexpected file-level crash for {filename}: {e}", exc_info=True)
            rejected.append({
                "filename": filename,
                "reason": f"System error: {str(e)}"
            })

    total_batch_time_ms = int((time.time() - batch_start_time) * 1000)
    
    batch_summary = {
        "total_files": len(files),
        "accepted_count": len(accepted),
        "rejected_count": len(rejected),
        "duplicates_count": duplicates_count,
        "ai_analysis_success": ai_success_count,
        "ai_analysis_skipped": ai_skipped_count,
        "total_batch_time_ms": total_batch_time_ms
    }

    response_content = {
        "accepted": accepted,
        "rejected": rejected,
        "batch_summary": batch_summary
    }

    # Standard status response code logic:
    # If no files were accepted and there were rejections, return 422
    if len(accepted) == 0 and len(rejected) > 0:
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content=response_content
        )

    return JSONResponse(
        status_code=status.HTTP_200_OK,
        content=response_content
    )
