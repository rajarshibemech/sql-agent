"""FastAPI application entry point."""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.config import settings
from src.utils.logger import setup_logger
from src.api.routes import router

logger = setup_logger(__name__)

# Create FastAPI application
app = FastAPI(
    title="SQL Query Chatbot API",
    description="Natural language SQL query interface for flight data analysis",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Configure CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(router, prefix="/api")


@app.on_event("startup")
async def startup_event() -> None:
    """Initialize services on application startup."""
    logger.info("=== SQL Query Chatbot API Starting ===")
    logger.info(f"Database: {settings.DATABASE_PATH}")
    logger.info(f"LLM Model: {settings.LLM_MODEL}")

    # Initialize database connection
    from src.services.database import DatabaseService

    db_service = DatabaseService()
    if db_service.test_connection():
        logger.info("Database connection verified")
    else:
        logger.warning("Database connection test failed")

    logger.info("=== Application Ready ===")


@app.on_event("shutdown")
async def shutdown_event() -> None:
    """Cleanup on application shutdown."""
    logger.info("=== Application Shutting Down ===")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "service": "SQL Query Chatbot API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/api/health",
    }
