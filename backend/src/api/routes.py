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
    SchemaResponse,
    TableInfo,
    ColumnInfo,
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

        # Build response - only include sql_query if it exists
        response_dict = {
            "status": "success",
            "answer": result["answer"],
            "execution_time_ms": execution_time,
        }
        
        # Only include sql_query if it exists in the result
        if "sql_query" in result:
            response_dict["sql_query"] = result["sql_query"]
        
        # Add visualization if agent determined it makes sense
        if result.get("visualization_type") and result.get("visualization_data"):
            try:
                response_dict["visualization"] = {
                    "type": result["visualization_type"],
                    "data": result["visualization_data"],
                    "config": result.get("visualization_config", {}),
                }
                logger.info(f"Visualization included in response: {result['visualization_type']}")
            except Exception as e:
                logger.warning(f"Failed to include visualization: {e}")
        
        return QueryResponse(**response_dict)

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


@router.get("/schema", response_model=SchemaResponse)
async def get_schema() -> SchemaResponse:
    """Get database schema information.

    Returns:
        SchemaResponse with table and column information
    """
    try:
        db_service = DatabaseService()
        db = db_service.get_db()

        tables_info = []

        # Get table names
        table_names = db.get_usable_table_names()

        for table_name in table_names:
            # Get table info
            table_info_result = db.run(f"PRAGMA table_info({table_name})")

            # Parse columns from PRAGMA result
            columns = []
            for line in table_info_result.strip().split('\n'):
                if line:
                    parts = line.split('|')
                    if len(parts) >= 3:
                        col_name = parts[1].strip()
                        col_type = parts[2].strip()
                        columns.append(ColumnInfo(name=col_name, type=col_type))

            # Get row count
            row_count_result = db.run(f"SELECT COUNT(*) FROM {table_name}")
            row_count = int(row_count_result.strip()) if row_count_result else 0

            tables_info.append(
                TableInfo(name=table_name, columns=columns, row_count=row_count)
            )

        return SchemaResponse(tables=tables_info)

    except Exception as e:
        logger.error(f"Schema retrieval failed: {e}")
        raise HTTPException(status_code=500, detail="Failed to retrieve schema")
