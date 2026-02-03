"""API route handlers."""

import time
from datetime import datetime
from fastapi import APIRouter, HTTPException
from src.models.query import (
    QueryRequest,
    QueryResponse,
    ErrorDetail,
    HealthResponse,
    ExamplesResponse,
    ExampleCategory,
)
from src.services.sql_agent import SQLAgentService
from src.services.visualization import VisualizationService
from src.services.database import DatabaseService
from src.utils.security import sanitize_input, detect_prompt_injection
from src.utils.logger import setup_logger

router = APIRouter()
logger = setup_logger(__name__)

# Initialize services (lazy initialization on first request)
_agent_service = None
_viz_service = VisualizationService()


def get_agent_service() -> SQLAgentService:
    """Get or create SQL agent service instance."""
    global _agent_service
    if _agent_service is None:
        _agent_service = SQLAgentService()
    return _agent_service


@router.post("/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest) -> QueryResponse:
    """Process natural language query and return results with visualization.

    Args:
        request: Query request with natural language question

    Returns:
        QueryResponse with answer, SQL query, and visualization data
    """
    start_time = time.time()
    logger.info(f"Received query: {request.query}")

    try:
        # Sanitize input
        clean_query = sanitize_input(request.query)

        # Check for prompt injection
        if detect_prompt_injection(clean_query):
            logger.warning(f"Prompt injection detected: {clean_query}")
            return QueryResponse(
                status="error",
                error=ErrorDetail(
                    code="INVALID_QUERY",
                    message="Query contains suspicious patterns and cannot be processed",
                ),
            )

        # Execute query via agent
        agent = get_agent_service()
        result = agent.query(clean_query)

        execution_time = int((time.time() - start_time) * 1000)
        logger.info(f"Query completed in {execution_time}ms")

        return QueryResponse(
            status="success",
            answer=result["answer"],
            sql_query=result["sql_query"],
            execution_time_ms=execution_time,
        )

    except ValueError as e:
        # Security validation error
        logger.error(f"Validation error: {e}")
        return QueryResponse(
            status="error",
            error=ErrorDetail(
                code="VALIDATION_FAILED",
                message="Query validation failed",
                details=str(e),
            ),
        )

    except Exception as e:
        # General execution error
        logger.error(f"Query execution failed: {e}", exc_info=True)
        return QueryResponse(
            status="error",
            error=ErrorDetail(
                code="QUERY_EXECUTION_FAILED",
                message="Unable to process query. Please try rephrasing your question.",
                details=str(e),
            ),
        )


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """Health check endpoint.

    Returns:
        HealthResponse with service status
    """
    try:
        # Check database connection
        db_service = DatabaseService()
        db_status = "connected" if db_service.test_connection() else "disconnected"

        # LLM service check (basic - just verify agent can be created)
        llm_status = "available"
        try:
            get_agent_service()
        except Exception:
            llm_status = "unavailable"

        overall_status = (
            "healthy"
            if db_status == "connected" and llm_status == "available"
            else "degraded"
        )

        return HealthResponse(
            status=overall_status,
            database=db_status,
            llm_service=llm_status,
            version="1.0.0",
            timestamp=datetime.utcnow(),
        )

    except Exception as e:
        logger.error(f"Health check failed: {e}")
        return HealthResponse(
            status="unhealthy",
            database="unknown",
            llm_service="unknown",
            version="1.0.0",
            timestamp=datetime.utcnow(),
        )


@router.get("/examples", response_model=ExamplesResponse)
async def get_examples() -> ExamplesResponse:
    """Get example queries for user guidance.

    Returns:
        ExamplesResponse with categorized example queries
    """
    return ExamplesResponse(
        examples=[
            ExampleCategory(
                category="Delays",
                queries=[
                    "What is the average departure delay?",
                    "Which airline has the most delays?",
                    "Show me average delays by month",
                ],
            ),
            ExampleCategory(
                category="Routes",
                queries=[
                    "How many flights from Houston to Dallas?",
                    "What's the busiest destination?",
                    "Show me all unique destinations",
                ],
            ),
            ExampleCategory(
                category="Airlines",
                queries=[
                    "Which airline has the most flights?",
                    "Compare average delays for Southwest and United",
                    "What carriers fly out of Houston?",
                ],
            ),
            ExampleCategory(
                category="Time Analysis",
                queries=[
                    "Which day of the week has the most delays?",
                    "What month had the longest average flight time?",
                    "Show flight counts by month",
                ],
            ),
        ]
    )
