import os
import time
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from app.parser.text_extractor import extract_text
from app.parser.resume_parser import parse_resume
from app.database.crud import save_parsed_resume, create_ai_analysis
from app.ai_engine.analyzer import safe_analyze_candidate, format_for_db
from app.utils.exceptions import CorruptedFileError
from app.utils.logger import logger

async def process_single_resume(
    filepath: str,
    original_filename: str,
    db: Session
) -> dict:
    """
    Day 6 — Task 4: Unified function that processes a single resume file.
    Runs text extraction, validation, field parsing, database persistence,
    and Gemini AI evaluation. Returns a dictionary summarizing the run.
    """
    start_time = time.time()
    try:
        logger.info(f"Pipeline started for: {original_filename}")
        
        # 1. Extract text and validate text yield (Corruption Check)
        raw_text = extract_text(filepath)
        if len(raw_text.strip()) < 100:
            raise CorruptedFileError(original_filename, "Could not extract text")
            
        # 2. Parse fields
        parsed = parse_resume(filepath)
        
        # 3. Save to database (includes candidate, education, experience, and skills)
        save_result = save_parsed_resume(db, parsed)
        candidate_id = save_result["candidate_id"]
        status = save_result["status"]
        
        # 4. Run Gemini AI and persist analysis (only for newly created candidate records)
        ai_data = None
        if status == "created":
            analysis = safe_analyze_candidate(parsed)
            if analysis:
                db_analysis = format_for_db(analysis)
                create_ai_analysis(db, candidate_id, db_analysis)
                ai_data = analysis
                
        processing_time_ms = int((time.time() - start_time) * 1000)
        logger.info(f"Pipeline succeeded for: {original_filename} ({processing_time_ms}ms)")
        
        return {
            "saved_as": os.path.basename(filepath),
            "candidate_id": candidate_id,
            "status": status,
            "processing_time_ms": processing_time_ms,
            "ai_analysis": ai_data,
            "error": None
        }
        
    except Exception as e:
        processing_time_ms = int((time.time() - start_time) * 1000)
        logger.error(f"Pipeline failed for {original_filename} in {processing_time_ms}ms: {e}")
        
        # Ensure database rollback if exception occurred inside SQLAlchemy transactions
        if isinstance(e, SQLAlchemyError):
            db.rollback()
            
        return {
            "saved_as": os.path.basename(filepath),
            "candidate_id": None,
            "status": "failed",
            "processing_time_ms": processing_time_ms,
            "ai_analysis": None,
            "error": str(e)
        }
