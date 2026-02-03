"""Pydantic models for API requests and responses."""

from typing import Any, Optional, Literal, List
from datetime import datetime
from pydantic import BaseModel, Field


class ChatContext(BaseModel):
    """Previous conversation message for context."""

    role: Literal["user", "assistant"]
    content: str


class QueryRequest(BaseModel):
    """User query request model."""

    query: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Natural language question about flight data",
    )
    context: Optional[List[ChatContext]] = Field(
        default=None, description="Previous conversation context"
    )

    class Config:
        """Pydantic configuration."""

        json_schema_extra = {
            "example": {
                "query": "What is the average departure delay?",
                "context": None,
            }
        }


class VisualizationData(BaseModel):
    """Visualization configuration and data."""

    type: Literal["bar", "line", "pie", "table", "none"]
    data: Optional[dict[str, Any]] = None
    config: Optional[dict[str, str]] = None


class ErrorDetail(BaseModel):
    """Error information model."""

    code: str
    message: str
    details: Optional[str] = None


class QueryResponse(BaseModel):
    """Response to query request."""

    status: Literal["success", "error"]
    answer: Optional[str] = None
    sql_query: Optional[str] = None
    result_data: Optional[Any] = None
    visualization: Optional[VisualizationData] = None
    error: Optional[ErrorDetail] = None
    execution_time_ms: Optional[int] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class HealthResponse(BaseModel):
    """Health check response model."""

    status: Literal["healthy", "degraded", "unhealthy"]
    database: str
    llm_service: str
    version: str
    timestamp: datetime


class ColumnInfo(BaseModel):
    """Database column information."""

    name: str
    type: str


class TableInfo(BaseModel):
    """Database table information."""

    name: str
    columns: List[ColumnInfo]
    row_count: int


class SchemaResponse(BaseModel):
    """Database schema response."""

    tables: List[TableInfo]


class ExampleCategory(BaseModel):
    """Category of example queries."""

    category: str
    queries: List[str]


class ExamplesResponse(BaseModel):
    """Example queries response."""

    examples: List[ExampleCategory]
