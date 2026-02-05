# Data Models & API Contracts

**Phase**: 1 - Design  
**Date**: 2026-02-03  
**Related**: [plan.md](./plan.md) | [research.md](./research.md)

## API Contracts

### Base URL
```
Development: http://localhost:8000
Production: TBD
```

### Endpoints

#### 1. POST `/api/query`

Submit a natural language query and receive results with optional visualization.

**Request**:
```json
{
  "query": "What is the average departure delay for flight AA428?",
  "context": [
    {
      "role": "user",
      "content": "Show me all flights from Houston"
    },
    {
      "role": "assistant", 
      "content": "Found 15,234 flights from Houston..."
    }
  ]
}
```

**Response** (Success):
```json
{
  "status": "success",
  "answer": "The average departure delay for flight AA428 is 12.5 minutes based on 156 flights in the database.",
  "sql_query": "SELECT AVG(DepDelay) as avg_delay FROM hflights WHERE FlightNum = 'AA428'",
  "result_data": {
    "avg_delay": 12.5,
    "row_count": 156
  },
  "visualization": {
    "type": "none",
    "data": null,
    "config": null
  },
  "execution_time_ms": 1234,
  "timestamp": "2026-02-03T10:30:45Z"
}
```

**Response** (With Visualization):
```json
{
  "status": "success",
  "answer": "Here's the average departure delay by month for 2011.",
  "sql_query": "SELECT Month, AVG(DepDelay) as avg_delay FROM hflights WHERE Year = 2011 GROUP BY Month ORDER BY Month LIMIT 1000",
  "result_data": [
    {"Month": 1, "avg_delay": 8.3},
    {"Month": 2, "avg_delay": 10.1},
    {"Month": 3, "avg_delay": 7.9}
  ],
  "visualization": {
    "type": "bar",
    "data": {
      "x": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12],
      "y": [8.3, 10.1, 7.9, 6.5, 9.2, 15.4, 12.8, 11.3, 8.7, 7.1, 9.8, 14.2],
      "labels": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    },
    "config": {
      "title": "Average Departure Delay by Month (2011)",
      "x_label": "Month",
      "y_label": "Average Delay (minutes)"
    }
  },
  "execution_time_ms": 2156,
  "timestamp": "2026-02-03T10:31:22Z"
}
```

**Response** (Error):
```json
{
  "status": "error",
  "error": {
    "code": "QUERY_EXECUTION_FAILED",
    "message": "Unable to process query. Please try rephrasing your question.",
    "details": "SQL generation failed: ambiguous column reference"
  },
  "timestamp": "2026-02-03T10:32:15Z"
}
```

**Status Codes**:
- `200`: Success
- `400`: Bad request (invalid input)
- `422`: Validation error
- `429`: Rate limit exceeded
- `500`: Internal server error
- `503`: Service unavailable (database/LLM issues)

---

#### 2. GET `/api/health`

Health check endpoint for monitoring.

**Response**:
```json
{
  "status": "healthy",
  "database": "connected",
  "llm_service": "available",
  "version": "1.0.0",
  "timestamp": "2026-02-03T10:33:00Z"
}
```

---

#### 3. GET `/api/schema`

Get database schema information for debugging.

**Response**:
```json
{
  "tables": [
    {
      "name": "hflights",
      "columns": [
        {"name": "Year", "type": "INTEGER"},
        {"name": "Month", "type": "INTEGER"},
        {"name": "DayofMonth", "type": "INTEGER"},
        {"name": "DayOfWeek", "type": "INTEGER"},
        {"name": "DepTime", "type": "TEXT"},
        {"name": "ArrTime", "type": "TEXT"},
        {"name": "FlightNum", "type": "TEXT"},
        {"name": "TailNum", "type": "TEXT"},
        {"name": "ActualElapsedTime", "type": "REAL"},
        {"name": "AirTime", "type": "REAL"},
        {"name": "ArrDelay", "type": "REAL"},
        {"name": "DepDelay", "type": "REAL"},
        {"name": "Origin", "type": "TEXT"},
        {"name": "Dest", "type": "TEXT"},
        {"name": "Distance", "type": "REAL"},
        {"name": "TaxiIn", "type": "REAL"},
        {"name": "TaxiOut", "type": "REAL"},
        {"name": "Cancelled", "type": "INTEGER"},
        {"name": "CancellationCode", "type": "TEXT"},
        {"name": "Diverted", "type": "INTEGER"}
      ],
      "row_count": 227496
    }
  ]
}
```

---

#### 4. GET `/api/examples`

Get example queries for user guidance.

**Response**:
```json
{
  "examples": [
    {
      "category": "Delays",
      "queries": [
        "What is the average departure delay?",
        "Which airline has the most delays?",
        "Show me delays by month"
      ]
    },
    {
      "category": "Routes",
      "queries": [
        "How many flights from Houston to Dallas?",
        "What's the busiest route?",
        "Show me all destinations from IAH"
      ]
    },
    {
      "category": "Airlines",
      "queries": [
        "Which airline has the most flights?",
        "Compare Southwest and United average delays",
        "Show me carriers by total distance flown"
      ]
    }
  ]
}
```

---

## Data Models

### Backend Models (Pydantic)

```python
from pydantic import BaseModel, Field
from typing import Optional, Literal, Any
from datetime import datetime

# Request Models

class ChatContext(BaseModel):
    """Previous conversation message"""
    role: Literal["user", "assistant"]
    content: str

class QueryRequest(BaseModel):
    """User query request"""
    query: str = Field(..., min_length=1, max_length=500, description="Natural language question")
    context: Optional[list[ChatContext]] = Field(default=None, description="Previous conversation context")
    
    class Config:
        json_schema_extra = {
            "example": {
                "query": "What is the average departure delay?",
                "context": None
            }
        }

# Response Models

class VisualizationData(BaseModel):
    """Visualization configuration and data"""
    type: Literal["bar", "line", "pie", "table", "none"]
    data: Optional[dict[str, Any]] = None
    config: Optional[dict[str, str]] = None

class ErrorDetail(BaseModel):
    """Error information"""
    code: str
    message: str
    details: Optional[str] = None

class QueryResponse(BaseModel):
    """Response to query request"""
    status: Literal["success", "error"]
    answer: Optional[str] = None
    sql_query: Optional[str] = None
    result_data: Optional[Any] = None
    visualization: Optional[VisualizationData] = None
    error: Optional[ErrorDetail] = None
    execution_time_ms: Optional[int] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

class HealthResponse(BaseModel):
    """Health check response"""
    status: Literal["healthy", "degraded", "unhealthy"]
    database: str
    llm_service: str
    version: str
    timestamp: datetime

class ColumnInfo(BaseModel):
    """Database column information"""
    name: str
    type: str

class TableInfo(BaseModel):
    """Database table information"""
    name: str
    columns: list[ColumnInfo]
    row_count: int

class SchemaResponse(BaseModel):
    """Database schema response"""
    tables: list[TableInfo]

class ExampleCategory(BaseModel):
    """Category of example queries"""
    category: str
    queries: list[str]

class ExamplesResponse(BaseModel):
    """Example queries response"""
    examples: list[ExampleCategory]
```

### Frontend Models (Python Dataclasses)

```python
from dataclasses import dataclass
from typing import Optional, Literal
from datetime import datetime

@dataclass
class Message:
    """Chat message"""
    role: Literal["user", "assistant"]
    content: str
    timestamp: datetime
    visualization: Optional[dict] = None
    error: bool = False

@dataclass
class VisualizationConfig:
    """Configuration for rendering charts"""
    chart_type: Literal["bar", "line", "pie", "table"]
    data: dict
    title: str
    x_label: Optional[str] = None
    y_label: Optional[str] = None
    
@dataclass
class AppState:
    """Streamlit app state"""
    messages: list[Message]
    is_loading: bool = False
    api_url: str = "http://localhost:8000"
```

---

## Database Schema

### Table: `hflights`

Houston airport flight data for 2011.

| Column | Type | Description | Example |
|--------|------|-------------|---------|
| Year | INTEGER | Year of flight | 2011 |
| Month | INTEGER | Month (1-12) | 6 |
| DayofMonth | INTEGER | Day of month (1-31) | 15 |
| DayOfWeek | INTEGER | Day of week (1-7) | 3 |
| DepTime | TEXT | Scheduled departure time | "0800" |
| ArrTime | TEXT | Scheduled arrival time | "1045" |
| FlightNum | TEXT | Flight number | "AA428" |
| TailNum | TEXT | Plane tail number | "N123AA" |
| ActualElapsedTime | REAL | Actual flight time (minutes) | 145.0 |
| AirTime | REAL | Time in air (minutes) | 128.0 |
| ArrDelay | REAL | Arrival delay (minutes) | 12.5 |
| DepDelay | REAL | Departure delay (minutes) | 8.3 |
| Origin | TEXT | Origin airport code | "IAH" |
| Dest | TEXT | Destination airport code | "DFW" |
| Distance | REAL | Flight distance (miles) | 224.0 |
| TaxiIn | REAL | Taxi in time (minutes) | 5.0 |
| TaxiOut | REAL | Taxi out time (minutes) | 12.0 |
| Cancelled | INTEGER | Cancellation flag (0/1) | 0 |
| CancellationCode | TEXT | Reason if cancelled | NULL |
| Diverted | INTEGER | Diversion flag (0/1) | 0 |
| arrival_timestamp | TEXT | Calculated arrival timestamp | "2011-06-15 10:45" |

**Indexes**: None (SQLite sequential scan sufficient for MVP dataset size)

**Row Count**: ~227,496 flights

---

## Error Codes

| Code | Description | Action |
|------|-------------|--------|
| `INVALID_QUERY` | Query is empty or malformed | Show validation error |
| `QUERY_TOO_LONG` | Query exceeds max length | Ask user to shorten |
| `SQL_GENERATION_FAILED` | LLM couldn't generate SQL | Suggest rephrasing |
| `SQL_VALIDATION_FAILED` | Generated SQL is unsafe | Log and return error |
| `QUERY_EXECUTION_FAILED` | SQL execution error | Suggest rephrasing |
| `QUERY_TIMEOUT` | Query exceeded 30s limit | Suggest simpler query |
| `DATABASE_UNAVAILABLE` | Cannot connect to database | Show retry message |
| `LLM_SERVICE_UNAVAILABLE` | LLM API error | Show retry message |
| `RATE_LIMIT_EXCEEDED` | Too many requests | Ask to wait |
| `INTERNAL_ERROR` | Unexpected server error | Log and show generic error |

---

## Validation Rules

### Input Validation

```python
# Query Request
- query: 1-500 characters, non-empty
- context: max 10 previous messages
- each context message: max 1000 characters

# Query Content
- No SQL comment markers (-- or /* */)
- No obvious SQL injection patterns
- No prompt injection patterns
```

### Output Validation

```python
# SQL Query
- Must start with SELECT
- Must include LIMIT clause
- Must not contain: INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, TRUNCATE
- Max 1000 rows in LIMIT

# Results
- Max 1000 rows returned
- Max 100KB response payload
- Timeout after 30 seconds
```

---

## Visualization Type Mapping

| Data Pattern | Visualization Type | Example Query |
|--------------|-------------------|---------------|
| Single numeric value | None (text only) | "What is the average delay?" |
| Time series (datetime + numeric) | Line chart | "Show delays over time" |
| Categories + single numeric | Bar chart | "Delays by airline" |
| Categories + percentage/proportion | Pie chart | "Distribution of carriers" |
| Multiple numeric columns | Table | "Show flight details" |
| Large result set (>50 rows) | Table with pagination | "List all flights from IAH" |

---

## Configuration

### Environment Variables

```bash
# Backend (.env)
DATABASE_PATH=/data/flight.db
GCP_SERVICE_ACCOUNT_PATH=../credentials/service-account-shared.json
LLM_MODEL=gemini-2.0-flash-exp
LLM_TEMPERATURE=0.0
MAX_QUERY_RESULTS=1000
QUERY_TIMEOUT_SECONDS=30
LOG_LEVEL=INFO
CORS_ORIGINS=["http://localhost:8501"]

# Frontend (.env)
BACKEND_API_URL=http://localhost:8000
```

### Constants

```python
# Backend constants
MAX_QUERY_LENGTH = 500
MAX_CONTEXT_MESSAGES = 10
MAX_RESULTS_ROWS = 1000
QUERY_TIMEOUT = 30  # seconds
MAX_RESPONSE_SIZE = 100 * 1024  # 100KB

# Frontend constants
MAX_MESSAGES_DISPLAY = 50
AUTO_SCROLL = True
CHART_HEIGHT = 400
```

---

## Next Steps

1. Create quickstart guide (quickstart.md)
2. Create contracts directory with OpenAPI spec
3. Break down into implementation tasks (tasks.md)
