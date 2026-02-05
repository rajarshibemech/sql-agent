# SQL Agent Development Guidelines

Auto-generated from feature plans. Last updated: 2026-02-03

## Active Technologies

### Backend
- **Language**: Python 3.10+
- **Framework**: FastAPI 0.109.0
- **AI/ML**: LangChain, LangChain-Google-GenAI, Google Gemini 2.0-flash-exp
- **Database**: SQLite3, SQLAlchemy 2.0.25
- **Validation**: Pydantic 2.5.3
- **Visualization**: Bokeh 3.3.0, Pandas 2.2.0
- **Server**: Uvicorn 0.27.0 (with standard extras)
- **Authentication**: GCP Service Account (google-auth, service-account-shared.json)

### Frontend
- **Framework**: Streamlit 1.31.0
- **HTTP Client**: Requests 2.31.0
- **Visualization**: Bokeh 3.3.0
- **Data**: Pandas 2.2.0

### Development Tools
- **Testing**: DISABLED for MVP (manual validation only)
- **Linting**: black 24.1.1, pylint 3.0.3, flake8 7.0.0, isort
- **Type Checking**: mypy 1.8.0
- **Security**: bandit 1.7.6, safety 3.0.1, detect-secrets
- **Environment**: python-dotenv 1.0.0

### Database
- **Type**: SQLite
- **Location**: `/data/flight.db`
- **Table**: `hflights` (Houston airport flight data, ~227K rows)

## Project Structure

```text
sql-agent/
├── data/
│   └── flight.db                    # SQLite database (227K flight records)
│
├── backend/
│   ├── src/
│   │   ├── main.py                  # FastAPI app entry point
│   │   ├── config.py                # Configuration management
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── query.py             # QueryRequest, QueryResponse models
│   │   │   └── visualization.py    # Visualization data models
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── sql_agent.py         # LangChain SQL agent service
│   │   │   ├── visualization.py    # Auto visualization generation
│   │   │   └── database.py          # Database connection management
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── routes.py            # API route handlers
│   │   │   └── middleware.py        # CORS, logging middleware
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── security.py          # SQL validation, sanitization
│   │       └── logger.py            # Structured logging
│   ├── tests/
│   │   ├── unit/                    # Unit tests
│   │   ├── integration/             # Integration tests
│   │   └── security/                # Security tests
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── app.py                   # Main Streamlit app
│   │   ├── components/
│   │   │   ├── chat.py              # Chat message components
│   │   │   ├── input.py             # Query input component
│   │   │   └── visualization.py    # Chart rendering
│   │   ├── services/
│   │   │   └── api_client.py        # Backend API client
│   │   └── utils/
│   │       └── formatters.py        # Response formatting
│   └── requirements.txt
│
└── .specify/
    ├── memory/
    │   ├── constitution.md          # Project constitution
    │   └── agent.md                 # This file
    └── specs/
        ├── spec.md                  # Feature specification
        ├── plan.md                  # Implementation plan
        ├── research.md              # Technical research
        ├── data-model.md            # API contracts & models
        └── quickstart.md            # Setup guide
```

## Commands

### Backend Development

```bash
# Setup
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run development server
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Code Quality
black src/ tests/                             # Format code
pylint src/ --fail-under=8.0                  # Lint (min 8.0/10)
flake8 src/ tests/                            # Style check
isort src/ tests/                             # Sort imports
mypy src/                                     # Type checking
bandit -r src/                                # Security scan
safety check                                  # Dependency vulnerabilities

# Pre-commit (run all checks)
black src/ tests/ && pylint src/ && flake8 src/ && mypy src/ && bandit -r src/
```

### Frontend Development

```bash
# Setup
cd frontend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# Run Streamlit
streamlit run src/app.py

# Testing
pytest tests/ -v
```

### Database Operations

```bash
# Connect to database
sqlite3 data/flight.db

# Quick queries
sqlite3 data/flight.db "SELECT COUNT(*) FROM hflights;"
sqlite3 data/flight.db ".schema hflights"
sqlite3 data/flight.db ".tables"

# Export schema
sqlite3 data/flight.db ".schema" > schema.sql
```

### API Testing

```bash
# Health check
curl http://localhost:8000/api/health

# Test query
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the average departure delay?"}'

# Get schema
curl http://localhost:8000/api/schema

# Get examples
curl http://localhost:8000/api/examples
```

### Docker (Future)

```bash
# Build and run
docker-compose up --build

# Run backend only
docker-compose up backend

# Run frontend only
docker-compose up frontend
```

## Code Style

### Python (PEP 8 + Black)

**Formatting**:
- Line length: 88 characters (Black default)
- Indentation: 4 spaces
- String quotes: Double quotes preferred
- Trailing commas in multi-line structures

**Type Hints** (Required):
```python
# Function signatures
def process_query(query: str, context: Optional[list[dict]] = None) -> QueryResponse:
    """Process natural language query and return results."""
    pass

# Variable annotations
result_data: dict[str, Any] = {}
messages: list[Message] = []
```

**Docstrings** (Google Style):
```python
def create_visualization(df: pd.DataFrame, query: str) -> VisualizationData:
    """Create visualization from query results.
    
    Args:
        df: Query result DataFrame
        query: Original user query text
        
    Returns:
        VisualizationData object with chart type and configuration
        
    Raises:
        ValueError: If DataFrame is empty or invalid
    """
    pass
```

**Imports** (isort):
```python
# Standard library
import os
from typing import Optional, List

# Third party
import pandas as pd
from fastapi import FastAPI
from pydantic import BaseModel

# Local
from src.models.query import QueryRequest
from src.services.sql_agent import SQLAgent
```

**Error Handling**:
```python
# Use specific exceptions
try:
    result = execute_query(sql)
except sqlite3.OperationalError as e:
    logger.error(f"Database error: {e}")
    raise HTTPException(status_code=500, detail="Database unavailable")
except Exception as e:
    logger.error(f"Unexpected error: {e}")
    raise
```

### LangChain Best Practices

**Agent Configuration**:
```python
from langchain_community.utilities import SQLDatabase
from langchain_community.agent_toolkits import create_sql_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from google.oauth2 import service_account
import json

# Load GCP credentials
with open('../credentials/service-account-shared.json', 'r') as f:
    credentials_info = json.load(f)
credentials = service_account.Credentials.from_service_account_info(credentials_info)

# Always use temperature=0 for SQL generation
llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash-exp",
    temperature=0,
    credentials=credentials
)

# Use verbose=True for debugging
agent = create_sql_agent(
    llm=llm,
    db=db,
    agent_type="zero-shot-react-description",
    verbose=True,
    max_iterations=15
)
```

**Custom Prompts**:
```python
from langchain.prompts import PromptTemplate

# Define domain-specific prompts
SQL_PREFIX = """You are a SQL expert for flight data analysis.
Only generate SELECT queries. Always include LIMIT clause.
Focus on: delays, routes, airlines, times, distances."""
```

**Security**:
```python
# Always validate SQL before execution
def validate_sql(query: str) -> bool:
    dangerous = ["INSERT", "UPDATE", "DELETE", "DROP", "ALTER"]
    return not any(kw in query.upper() for kw in dangerous)

# Sanitize inputs
def sanitize_input(text: str) -> str:
    # Remove SQL comments
    text = re.sub(r'--.*$', '', text, flags=re.MULTILINE)
    return text.strip()
```

### FastAPI Patterns

**Route Definitions**:
```python
@app.post("/api/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest) -> QueryResponse:
    """Process natural language query."""
    try:
        result = await process_query(request.query)
        return QueryResponse(status="success", **result)
    except Exception as e:
        return QueryResponse(
            status="error",
            error=ErrorDetail(code="INTERNAL_ERROR", message=str(e))
        )
```

**Dependency Injection**:
```python
from fastapi import Depends

def get_db() -> SQLDatabase:
    """Database dependency."""
    return SQLDatabase.from_uri(settings.DATABASE_PATH)

@app.post("/api/query")
async def query(request: QueryRequest, db: SQLDatabase = Depends(get_db)):
    pass
```

### Streamlit Patterns

**State Management**:
```python
import streamlit as st

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

# Update state
st.session_state.messages.append(new_message)
```

**Layout**:
```python
# Use containers for structure
with st.container():
    st.title("SQL Query Chatbot")
    
# Columns for layout
col1, col2 = st.columns([2, 1])
with col1:
    st.chat_message("user")
with col2:
    st.bokeh_chart(fig)
```

## Security Guidelines

### Input Validation
- Sanitize all user inputs (remove SQL comments, special chars)
- Validate query length (max 500 characters)
- Detect prompt injection patterns
- Limit context history (max 10 messages)

### SQL Security
- Only SELECT queries allowed (validate before execution)
- Always include LIMIT clause (max 1000 rows)
- Use parameterized queries via SQLAlchemy
- Set query timeout (30 seconds)
- Read-only database connection recommended

### API Security
- CORS configured for development (restrict in production)
- Rate limiting (implement in production)
- Input/output size limits
- No authentication for MVP (add in production)

### Secrets Management
- Use environment variables for API keys
- Never commit `.env` files
- Use `detect-secrets` pre-commit hook
- Rotate API keys regularly

## Testing Standards

### Coverage Requirements
- Minimum 80% code coverage
- 100% coverage for security-critical code

### Test Structure
```python
# tests/unit/test_sql_agent.py
import pytest
from src.services.sql_agent import SQLAgent

class TestSQLAgent:
    @pytest.fixture
    def agent(self):
        return SQLAgent(db_path="test.db")
    
    def test_simple_query(self, agent):
        result = agent.query("What is the average delay?")
        assert result is not None
        assert "average" in result.lower()
    
    def test_sql_injection_prevention(self, agent):
        with pytest.raises(ValueError):
            agent.query("SELECT * FROM users; DROP TABLE hflights;")
```

### Security Tests
```python
# tests/security/test_sql_injection.py
SQL_INJECTION_TESTS = [
    "'; DROP TABLE hflights; --",
    "1' OR '1'='1",
    "SELECT * FROM users; --",
]

@pytest.mark.parametrize("injection", SQL_INJECTION_TESTS)
def test_sql_injection_blocked(injection):
    response = client.post("/api/query", json={"query": injection})
    assert response.status_code in [400, 422]
```

## Configuration

### Environment Variables

**Backend (.env)**:
```bash
DATABASE_PATH=/data/flight.db
GCP_SERVICE_ACCOUNT_PATH=../credentials/service-account-shared.json
LLM_MODEL=gemini-2.0-flash-exp
LLM_TEMPERATURE=0.0
MAX_QUERY_RESULTS=1000
QUERY_TIMEOUT_SECONDS=30
LOG_LEVEL=INFO
CORS_ORIGINS=["http://localhost:8501"]
```

**Frontend (.env)**:
```bash
BACKEND_API_URL=http://localhost:8000
```

## Recent Changes

### Feature: Natural Language SQL Query Chatbot (2026-02-03)
- Added FastAPI backend with LangChain SQL agent
- Added Streamlit frontend with chat interface
- Implemented automatic visualization generation (Bokeh)
- Added security controls (SQL injection, prompt injection prevention)
- Configured linting and testing infrastructure
- Database setup with flight data (~227K records)

<!-- MANUAL ADDITIONS START -->

## Common Patterns

### Adding a New API Endpoint

1. Define Pydantic models in `backend/src/models/`
2. Add route in `backend/src/api/routes.py`
3. Implement service logic in `backend/src/services/`
4. Add tests in `backend/tests/`
5. Update API documentation

### Adding a New Visualization Type

1. Add logic in `backend/src/services/visualization.py`
2. Update `VisualizationData` model if needed
3. Add rendering in `frontend/src/components/visualization.py`
4. Test with appropriate query

### Debugging Tips

**Backend Issues**:
- Check logs: `tail -f backend/logs/app.log`
- Enable verbose mode in LangChain agent
- Test SQL directly in SQLite
- Verify environment variables loaded

**Frontend Issues**:
- Check browser console for errors
- Verify API connection with health check
- Test API endpoints with curl
- Check Streamlit session state

<!-- MANUAL ADDITIONS END -->
