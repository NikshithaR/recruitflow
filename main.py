from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.exc import SQLAlchemyError
from app.database.connection import engine, Base, get_db
# Import models to register them on Base.metadata before create_all
from app.models.models import Candidate, Education, Experience, Skill, AIAnalysis
from app.routes.upload import router as upload_router
from app.routes.candidates import router as candidates_router
from app.database.crud import get_system_stats
from app.middleware.error_handler import (
    invalid_file_format_handler,
    file_too_large_handler,
    corrupted_file_handler,
    gemini_unavailable_handler,
    candidate_not_found_handler,
    sqlalchemy_error_handler,
    general_exception_handler
)
from app.utils.exceptions import (
    InvalidFileFormatError,
    FileTooLargeError,
    CorruptedFileError,
    GeminiUnavailableError,
    CandidateNotFoundError
)
from app.utils.logger import logger

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup: Auto-create tables via SQLAlchemy
    try:
        logger.info("Starting up: Creating database tables if they do not exist...")
        Base.metadata.create_all(bind=engine)
        logger.info("Database tables checked/created successfully.")
        logger.info("RecruitFlow Intelligence Engine started — Phase 1 ready")
    except Exception as e:
        logger.warning(f"Warning: Database startup connection/creation failed: {e}")
        logger.warning("Please ensure your database server is running and configuration in .env is correct.")
    yield
    # Shutdown logic (if any)
    logger.info("Shutting down RecruitFlow Intelligence Engine...")

app = FastAPI(
    title="RecruitFlow Intelligence Engine",
    description="Phase 1: AI-powered resume parsing and analysis system.",
    version="1.0.0",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include the routers with prefix /api/v1
app.include_router(upload_router, prefix="/api/v1")
app.include_router(candidates_router, prefix="/api/v1")

# Register exception handlers
app.add_exception_handler(InvalidFileFormatError, invalid_file_format_handler)
app.add_exception_handler(FileTooLargeError, file_too_large_handler)
app.add_exception_handler(CorruptedFileError, corrupted_file_handler)
app.add_exception_handler(GeminiUnavailableError, gemini_unavailable_handler)
app.add_exception_handler(CandidateNotFoundError, candidate_not_found_handler)
app.add_exception_handler(SQLAlchemyError, sqlalchemy_error_handler)
app.add_exception_handler(Exception, general_exception_handler)

@app.get("/health")
def health_check():
    """
    Health check endpoint to verify that the API is up and running.
    """
    return {"status": "ok", "service": "RecruitFlow"}

@app.get("/api/v1/health")
def api_health_check():
    """
    API health check endpoint at /api/v1/health.
    """
    return {"status": "ok", "service": "RecruitFlow"}

@app.get("/api/v1/stats", tags=["Stats"])
def get_stats(db = Depends(get_db)):
    """
    GET /api/v1/stats
    Returns system-wide candidate statistics.
    """
    return get_system_stats(db)
