"""
JobTinder - AI-Powered Job Matching Platform
Main FastAPI application entry point.
"""
import os
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# Import database initialization

# Import database initialization
from backend.db.database import init_db

# Import routers
from backend.auth.router import router as auth_router
from backend.api.candidates import router as candidates_router
from backend.api.jobs import router as jobs_router
from backend.api.matching import router as matching_router
from backend.api.admin import router as admin_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    logger.info("Starting JobTinder application...")
    
    # Initialize database tables
    try:
        init_db()
        logger.info("Database tables initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
    
    # Pre-load ML models (optional, for faster first request)
    # Disabled for Python 3.14 compatibility - ML models loaded on demand
    # try:
    #     from ml.parser import get_parser
    #     from ml.embedder import get_embedder
    #     
    #     logger.info("Loading ML models...")
    #     get_parser()
    #     logger.info("ML models loaded successfully")
    # except Exception as e:
    #     logger.warning(f"Could not pre-load ML models: {e}")
    
    yield
    
    # Shutdown
    logger.info("Shutting down JobTinder application...")


# Create FastAPI application
app = FastAPI(
    title="JobTinder API",
    description="""
    JobTinder is an AI-powered job matching platform that connects candidates with recruiters.
    
    ## Features
    
    * **CV Parsing**: Upload PDF resumes and automatically extract skills, experience, and qualifications
    * **AI Matching**: Semantic matching using embeddings and vector search
    * **Scoring Engine**: Multi-factor scoring (skills, experience, company prestige, seniority)
    * **Candidate Dashboard**: View job fit scores and matched opportunities
    * **Recruiter Dashboard**: Create jobs and view ranked candidate lists
    
    ## Authentication
    
    All endpoints (except registration and login) require JWT authentication.
    Use the `/auth/login` endpoint to obtain a token, then include it in the
    `Authorization` header as `Bearer <token>`.
    """,
    version="1.0.0",
    lifespan=lifespan,
    docs_url="/docs",
    redoc_url="/redoc"
)

# Configure CORS
cors_origins = os.getenv("CORS_ORIGINS", "http://localhost:5173,http://localhost:3000")
origins = [origin.strip() for origin in cors_origins.split(",")]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Unhandled exception: {exc}", exc_info=True)
    return JSONResponse(
        status_code=500,
        content={"detail": "An internal server error occurred"}
    )


# Health check endpoint
@app.get("/health", tags=["Health"])
async def health_check():
    """Check if the API is running."""
    return {
        "status": "healthy",
        "service": "JobTinder API",
        "version": "1.0.0"
    }


# Root endpoint
@app.get("/", tags=["Root"])
async def root():
    """API root endpoint."""
    return {
        "message": "Welcome to JobTinder API",
        "docs": "/docs",
        "redoc": "/redoc",
        "health": "/health"
    }


# Include routers
app.include_router(auth_router)
app.include_router(candidates_router)
app.include_router(jobs_router)
app.include_router(matching_router)
app.include_router(admin_router)


if __name__ == "__main__":
    import uvicorn
    
    host = os.getenv("HOST", "0.0.0.0")
    port = int(os.getenv("PORT", "8000"))
    reload = os.getenv("RELOAD", "true").lower() == "true"
    
    uvicorn.run(
        "main:app",
        host=host,
        port=port,
        reload=reload,
        log_level="info"
    )
