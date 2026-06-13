from fastapi import Request, status
from fastapi.responses import JSONResponse
from sqlalchemy.exc import SQLAlchemyError
from app.utils.exceptions import (
    InvalidFileFormatError,
    FileTooLargeError,
    CorruptedFileError,
    GeminiUnavailableError,
    CandidateNotFoundError
)
from app.utils.logger import logger

async def invalid_file_format_handler(request: Request, exc: InvalidFileFormatError):
    logger.warning(f"File validation failed: {exc.filename} is of invalid format.")
    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content={
            "error": "unsupported_format",
            "filename": exc.filename,
            "message": exc.message
        }
    )

async def file_too_large_handler(request: Request, exc: FileTooLargeError):
    logger.warning(f"File validation failed: {exc.filename} exceeds the file size limit.")
    return JSONResponse(
        status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
        content={
            "error": "file_too_large",
            "filename": exc.filename,
            "max_mb": exc.max_mb
        }
    )

async def corrupted_file_handler(request: Request, exc: CorruptedFileError):
    logger.warning(f"Text extraction failed: {exc.filename} has low yield or is empty/corrupted.")
    return JSONResponse(
        status_code=status.HTTP_400_BAD_REQUEST,
        content={
            "error": "corrupted_file",
            "filename": exc.filename,
            "message": exc.message
        }
    )

async def gemini_unavailable_handler(request: Request, exc: GeminiUnavailableError):
    logger.error("Gemini AI API connection failed or is unavailable.")
    return JSONResponse(
        status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
        headers={"Retry-After": "30"},
        content={
            "error": "ai_unavailable",
            "message": exc.message,
            "retry_after_seconds": 30
        }
    )

async def candidate_not_found_handler(request: Request, exc: CandidateNotFoundError):
    logger.warning(f"Query failure: Candidate with ID {exc.candidate_id} not found.")
    return JSONResponse(
        status_code=status.HTTP_404_NOT_FOUND,
        content={
            "error": "not_found",
            "resource": "candidate",
            "id": exc.candidate_id
        }
    )

async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
    logger.error(f"Database error encountered: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "database_error",
            "message": "Internal error, please retry"
        }
    )

async def general_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unexpected system error: {exc}", exc_info=True)
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "internal_error",
            "message": "Something went wrong"
        }
    )
