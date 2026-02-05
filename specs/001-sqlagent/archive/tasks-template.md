# Implementation Tasks: Natural Language SQL Query Chatbot

**Branch**: `feature-sqlagent`  
**Date**: 2026-02-03  
**Related**: [spec.md](./spec.md) | [plan.md](./plan.md) | [quickstart.md](./quickstart.md)

## Task Breakdown by Phase

### Phase 0: Project Setup ✅

- [x] Initialize project structure
- [x] Create specification documents
- [x] Set up constitution and guidelines
- [x] Document architecture decisions

---

## Phase 1: Core Infrastructure (Priority: P1)

### 1.1 Backend Foundation

#### Task 1.1.1: Project Structure Setup
**Priority**: P1  
**Estimate**: 1 hour  
**Dependencies**: None

**Checklist**:
- [x] Create backend directory structure (`src/`, `tests/`, subdirectories)
- [ ] Create `requirements.txt` with all dependencies
- [ ] Create `requirements-dev.txt` with dev dependencies
- [ ] Set up virtual environment
- [ ] Create `.env.example` file with required variables
- [ ] Create `.gitignore` for Python projects
- [ ] Install all dependencies

**Acceptance Criteria**:
- All directories exist per plan.md
- Dependencies install without errors
- Virtual environment activates successfully

---

#### Task 1.1.2: Configuration Management
**Priority**: P1  
**Estimate**: 1 hour  
**Dependencies**: 1.1.1

**Files to Create**:
- `backend/src/config.py`

**Implementation**:
```python
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    DATABASE_PATH: str = "../data/flight.db"
    OPENAI_API_KEY: str
    LLM_MODEL: str = "gpt-4"
    LLM_TEMPERATURE: float = 0.0
    MAX_QUERY_RESULTS: int = 1000
    QUERY_TIMEOUT_SECONDS: int = 30
    LOG_LEVEL: str = "INFO"
    CORS_ORIGINS: List[str] = ["http://localhost:8501"]
    
    class Config:
        env_file = ".env"

settings = Settings()
```

**Checklist**:
- [x] Create `config.py` with Settings class
- [x] Load environment variables from `.env`
- [x] Validate required settings on startup
- [x] Add type hints for all settings
- [x] Document each setting in docstring
- [x] Load GCP service account credentials from JSON file
- [x] Extract project ID from service account
- [x] Create `.env.example` template file

**Acceptance Criteria**:
- Settings load from `.env` file
- Missing required settings raise clear errors
- Settings are typed and validated

---

#### Task 1.1.3: Logging Setup
**Priority**: P1  
**Estimate**: 1 hour  
**Dependencies**: 1.1.2

**Files to Create**:
- `backend/src/utils/logger.py`

**Implementation**:
```python
import logging
import sys
from src.config import settings

def setup_logger(name: str) -> logging.Logger:
    """Configure structured logging"""
    logger = logging.getLogger(name)
    logger.setLevel(settings.LOG_LEVEL)
    
    handler = logging.StreamHandler(sys.stdout)
    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    handler.setFormatter(formatter)
    logger.addHandler(handler)
    
    return logger
```

**Checklist**:
- [ ] Create logger utility module
- [ ] Configure log format (timestamp, level, message)
- [ ] Set log level from config
- [ ] Add file handler for persistent logs
- [ ] Test logging at different levels

**Acceptance Criteria**:
- Logs output to console and file
- Log level configurable via environment
- Structured format includes timestamp and level

---

#### Task 1.1.4: Database Connection
**Priority**: P1  
**Estimate**: 2 hours  
**Dependencies**: 1.1.2, 1.1.3

**Files to Create**:
- `backend/src/services/database.py`

**Implementation**:
```python
from langchain_community.utilities import SQLDatabase
from src.config import settings
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class DatabaseService:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize database connection"""
        try:
            self.db = SQLDatabase.from_uri(f"sqlite:///{settings.DATABASE_PATH}")
            logger.info(f"Connected to database: {settings.DATABASE_PATH}")
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            raise
    
    def get_db(self) -> SQLDatabase:
        return self.db
```

**Checklist**:
- [ ] Create DatabaseService singleton class
- [ ] Implement SQLDatabase connection via LangChain
- [ ] Add connection error handling
- [ ] Add logging for connection events
- [ ] Verify connection to flight.db
- [ ] Test with sample query

**Acceptance Criteria**:
- Successfully connects to SQLite database
- Singleton pattern ensures single connection
- Errors logged with details
- Can execute test query

---

### 1.2 Pydantic Models

#### Task 1.2.1: Request/Response Models
**Priority**: P1  
**Estimate**: 2 hours  
**Dependencies**: None

**Files to Create**:
- `backend/src/models/__init__.py`
- `backend/src/models/query.py`
- `backend/src/models/visualization.py`

**Implementation** (`backend/src/models/query.py`):
```python
from pydantic import BaseModel, Field
from typing import Optional, Literal, Any
from datetime import datetime

class ChatContext(BaseModel):
    role: Literal["user", "assistant"]
    content: str

class QueryRequest(BaseModel):
    query: str = Field(..., min_length=1, max_length=500)
    context: Optional[list[ChatContext]] = None

class VisualizationData(BaseModel):
    type: Literal["bar", "line", "pie", "table", "none"]
    data: Optional[dict[str, Any]] = None
    config: Optional[dict[str, str]] = None

class ErrorDetail(BaseModel):
    code: str
    message: str
    details: Optional[str] = None

class QueryResponse(BaseModel):
    status: Literal["success", "error"]
    answer: Optional[str] = None
    sql_query: Optional[str] = None
    result_data: Optional[Any] = None
    visualization: Optional[VisualizationData] = None
    error: Optional[ErrorDetail] = None
    execution_time_ms: Optional[int] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)
```

**Checklist**:
- [ ] Create all models from data-model.md
- [ ] Add field validations (min/max length, patterns)
- [ ] Add docstrings for each model
- [ ] Add example schemas for documentation
- [ ] Test model validation with valid/invalid data

**Acceptance Criteria**:
- All models defined with proper types
- Validation works correctly
- Models serialize/deserialize properly
- FastAPI auto-generates correct OpenAPI docs

---

### 1.3 Security Layer

#### Task 1.3.1: Input Sanitization
**Priority**: P1  
**Estimate**: 2 hours  
**Dependencies**: None

**Files to Create**:
- `backend/src/utils/security.py`

**Implementation**:
```python
import re
from typing import Tuple, Optional

INJECTION_PATTERNS = [
    r"ignore\s+(previous|above|all)\s+instructions?",
    r"you\s+are\s+now",
    r"forget\s+(everything|all|previous)",
    r"system\s*:\s*",
]

DANGEROUS_SQL_KEYWORDS = [
    "INSERT", "UPDATE", "DELETE", "DROP", "ALTER", 
    "CREATE", "TRUNCATE", "EXEC", "EXECUTE"
]

def sanitize_input(user_input: str) -> str:
    """Remove SQL comment markers and trim"""
    sanitized = re.sub(r'--.*$', '', user_input, flags=re.MULTILINE)
    sanitized = re.sub(r'/\*.*?\*/', '', sanitized, flags=re.DOTALL)
    return sanitized.strip()

def detect_prompt_injection(text: str) -> bool:
    """Detect prompt injection patterns"""
    text_lower = text.lower()
    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text_lower):
            return True
    return False

def validate_sql(sql: str) -> Tuple[bool, Optional[str]]:
    """Validate SQL is safe SELECT query"""
    sql_upper = sql.upper().strip()
    
    if not sql_upper.startswith("SELECT"):
        return False, "Only SELECT queries allowed"
    
    for keyword in DANGEROUS_SQL_KEYWORDS:
        if keyword in sql_upper:
            return False, f"Dangerous operation: {keyword}"
    
    if "LIMIT" not in sql_upper:
        return False, "Query must include LIMIT"
    
    return True, None
```

**Checklist**:
- [ ] Implement input sanitization (remove SQL comments)
- [ ] Implement prompt injection detection
- [ ] Implement SQL validation (SELECT-only, LIMIT required)
- [ ] Add tests for each security function
- [ ] Test with attack vectors from OWASP

**Acceptance Criteria**:
- All SQL injection patterns blocked
- Prompt injection patterns detected
- Only SELECT queries with LIMIT allowed
- Security tests pass 100%

---

### 1.4 LangChain SQL Agent

#### Task 1.4.1: SQL Agent Service
**Priority**: P1  
**Estimate**: 4 hours  
**Dependencies**: 1.1.4, 1.3.1

**Files to Create**:
- `backend/src/services/sql_agent.py`

**Implementation**:
```python
from langchain_community.agent_toolkits import create_sql_agent
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from src.services.database import DatabaseService
from src.config import settings
from src.utils.security import validate_sql
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

SQL_PREFIX = """You are a SQL expert for flight data analysis.
You can only answer questions about the hflights table.

RULES:
1. Generate only SELECT queries
2. Always include LIMIT clause (max {max_results})
3. Focus on: delays, routes, airlines, times, distances
4. If question is not about flight data, say "I can only answer questions about flight data"

The hflights table contains Houston airport flights with columns:
Year, Month, DayofMonth, DayOfWeek, DepTime, ArrTime, FlightNum, 
Carrier, Origin, Dest, Distance, DepDelay, ArrDelay, etc.
"""

class SQLAgentService:
    def __init__(self):
        self.db = DatabaseService().get_db()
        self.llm = ChatOpenAI(
            model=settings.LLM_MODEL,
            temperature=settings.LLM_TEMPERATURE
        )
        self.agent = create_sql_agent(
            llm=self.llm,
            db=self.db,
            agent_type="openai-tools",
            verbose=True,
            max_iterations=15,
            prefix=SQL_PREFIX.format(max_results=settings.MAX_QUERY_RESULTS)
        )
    
    def query(self, question: str) -> dict:
        """Execute natural language query"""
        try:
            result = self.agent.run(question)
            # Extract SQL from agent logs
            sql_query = self._extract_sql_from_agent()
            
            # Validate SQL
            is_valid, error = validate_sql(sql_query)
            if not is_valid:
                raise ValueError(f"Invalid SQL: {error}")
            
            return {
                "answer": result,
                "sql_query": sql_query
            }
        except Exception as e:
            logger.error(f"Query failed: {e}")
            raise
```

**Checklist**:
- [ ] Create SQLAgentService class
- [ ] Configure LangChain agent with custom prompt
- [ ] Implement query execution method
- [ ] Extract SQL from agent execution
- [ ] Validate generated SQL before execution
- [ ] Add error handling and logging
- [ ] Test with various natural language queries

**Acceptance Criteria**:
- Agent generates valid SQL from natural language
- SQL is validated before execution
- Results returned in expected format
- Errors handled gracefully

---

### 1.5 Visualization Service

#### Task 1.5.1: Chart Type Selection
**Priority**: P2  
**Estimate**: 3 hours  
**Dependencies**: 1.4.1

**Files to Create**:
- `backend/src/services/visualization.py`

**Implementation**:
```python
import pandas as pd
from src.models.query import VisualizationData
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

class VisualizationService:
    
    @staticmethod
    def create_visualization(
        df: pd.DataFrame, 
        query: str
    ) -> VisualizationData:
        """Determine and create visualization from data"""
        
        if df.empty or len(df) == 0:
            return VisualizationData(type="none")
        
        # Single value - no chart
        if len(df) == 1 and len(df.columns) == 1:
            return VisualizationData(type="none")
        
        # Analyze data structure
        numeric_cols = df.select_dtypes(include=['number']).columns.tolist()
        categorical_cols = df.select_dtypes(include=['object']).columns.tolist()
        datetime_cols = df.select_dtypes(include=['datetime64']).columns.tolist()
        
        # Time series - line chart
        if datetime_cols and numeric_cols:
            return VisualizationData(
                type="line",
                data={
                    "x": df[datetime_cols[0]].tolist(),
                    "y": df[numeric_cols[0]].tolist(),
                    "labels": [datetime_cols[0], numeric_cols[0]]
                },
                config={
                    "title": f"{numeric_cols[0]} over time",
                    "x_label": datetime_cols[0],
                    "y_label": numeric_cols[0]
                }
            )
        
        # Categorical + Numeric
        if categorical_cols and numeric_cols:
            query_lower = query.lower()
            
            # Pie chart for percentage/proportion
            if any(w in query_lower for w in ['percentage', 'proportion', 'distribution']):
                return VisualizationData(
                    type="pie",
                    data={
                        "labels": df[categorical_cols[0]].tolist(),
                        "values": df[numeric_cols[0]].tolist()
                    },
                    config={"title": f"{numeric_cols[0]} by {categorical_cols[0]}"}
                )
            
            # Bar chart otherwise
            return VisualizationData(
                type="bar",
                data={
                    "x": df[categorical_cols[0]].tolist(),
                    "y": df[numeric_cols[0]].tolist(),
                    "labels": [categorical_cols[0], numeric_cols[0]]
                },
                config={
                    "title": f"{numeric_cols[0]} by {categorical_cols[0]}",
                    "x_label": categorical_cols[0],
                    "y_label": numeric_cols[0]
                }
            )
        
        # Default: table
        return VisualizationData(type="table", data=df.to_dict('records'))
```

**Checklist**:
- [ ] Implement data profiling (detect column types)
- [ ] Implement chart type selection rules
- [ ] Create visualization data for each chart type
- [ ] Add configuration for titles and labels
- [ ] Test with various data patterns
- [ ] Handle edge cases (empty data, single row, etc.)

**Acceptance Criteria**:
- Correct chart type selected for different data patterns
- Visualization data properly formatted
- Edge cases handled gracefully

---

### 1.6 FastAPI Application

#### Task 1.6.1: Main Application Setup
**Priority**: P1  
**Estimate**: 2 hours  
**Dependencies**: 1.1.2, 1.1.3

**Files to Create**:
- `backend/src/main.py`
- `backend/src/api/__init__.py`
- `backend/src/api/middleware.py`

**Implementation** (`backend/src/main.py`):
```python
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from src.config import settings
from src.utils.logger import setup_logger
from src.api.routes import router

logger = setup_logger(__name__)

app = FastAPI(
    title="SQL Query Chatbot API",
    description="Natural language SQL query interface",
    version="1.0.0"
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(router, prefix="/api")

@app.on_event("startup")
async def startup_event():
    logger.info("Application starting up")
    # Initialize database connection
    from src.services.database import DatabaseService
    DatabaseService()

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Application shutting down")
```

**Checklist**:
- [ ] Create FastAPI app instance
- [ ] Configure CORS middleware
- [ ] Add startup/shutdown events
- [ ] Configure logging middleware
- [ ] Add API documentation metadata
- [ ] Test app starts without errors

**Acceptance Criteria**:
- FastAPI app starts successfully
- CORS configured correctly
- Auto-generated docs accessible at /docs
- Logs startup events

---

#### Task 1.6.2: API Routes
**Priority**: P1  
**Estimate**: 4 hours  
**Dependencies**: 1.4.1, 1.5.1, 1.2.1

**Files to Create**:
- `backend/src/api/routes.py`

**Implementation**:
```python
from fastapi import APIRouter, HTTPException
from src.models.query import QueryRequest, QueryResponse, ErrorDetail
from src.services.sql_agent import SQLAgentService
from src.services.visualization import VisualizationService
from src.utils.security import sanitize_input, detect_prompt_injection
from src.utils.logger import setup_logger
import time
import pandas as pd

router = APIRouter()
logger = setup_logger(__name__)
agent = SQLAgentService()
viz_service = VisualizationService()

@router.post("/query", response_model=QueryResponse)
async def query_endpoint(request: QueryRequest) -> QueryResponse:
    """Process natural language query"""
    start_time = time.time()
    
    try:
        # Sanitize input
        clean_query = sanitize_input(request.query)
        
        # Check for prompt injection
        if detect_prompt_injection(clean_query):
            return QueryResponse(
                status="error",
                error=ErrorDetail(
                    code="INVALID_QUERY",
                    message="Query contains suspicious patterns"
                )
            )
        
        # Execute query via agent
        result = agent.query(clean_query)
        
        # Get result data if available
        # Create visualization
        df = pd.DataFrame(result.get("result_data", []))
        visualization = viz_service.create_visualization(df, clean_query)
        
        execution_time = int((time.time() - start_time) * 1000)
        
        return QueryResponse(
            status="success",
            answer=result["answer"],
            sql_query=result["sql_query"],
            result_data=result.get("result_data"),
            visualization=visualization,
            execution_time_ms=execution_time
        )
        
    except Exception as e:
        logger.error(f"Query execution failed: {e}")
        return QueryResponse(
            status="error",
            error=ErrorDetail(
                code="QUERY_EXECUTION_FAILED",
                message="Unable to process query",
                details=str(e)
            )
        )

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    # Check database connection
    # Check LLM service
    return {
        "status": "healthy",
        "database": "connected",
        "llm_service": "available",
        "version": "1.0.0"
    }

@router.get("/schema")
async def get_schema():
    """Get database schema"""
    from src.services.database import DatabaseService
    db = DatabaseService().get_db()
    # Return table schema
    pass

@router.get("/examples")
async def get_examples():
    """Get example queries"""
    return {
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
            }
        ]
    }
```

**Checklist**:
- [ ] Implement POST /api/query endpoint
- [ ] Implement GET /api/health endpoint
- [ ] Implement GET /api/schema endpoint
- [ ] Implement GET /api/examples endpoint
- [ ] Add error handling for all endpoints
- [ ] Add logging for requests/responses
- [ ] Test each endpoint manually

**Acceptance Criteria**:
- All endpoints return correct response models
- Error handling works properly
- Logs capture important events
- OpenAPI docs show all endpoints

---

## Phase 2: Frontend (Priority: P1-P2)

### 2.1 Frontend Setup

#### Task 2.1.1: Project Structure
**Priority**: P1  
**Estimate**: 1 hour  
**Dependencies**: None

**Checklist**:
- [ ] Create frontend directory structure
- [ ] Create `requirements.txt` for frontend
- [ ] Set up virtual environment
- [ ] Create `.streamlit/config.toml`
- [ ] Create `.env` file with BACKEND_API_URL
- [ ] Install dependencies

**Acceptance Criteria**:
- All directories exist
- Dependencies install successfully
- Streamlit config loaded

---

#### Task 2.1.2: API Client
**Priority**: P1  
**Estimate**: 2 hours  
**Dependencies**: 2.1.1

**Files to Create**:
- `frontend/src/services/api_client.py`

**Implementation**:
```python
import requests
from typing import Optional
import os
from dotenv import load_dotenv

load_dotenv()

class APIClient:
    def __init__(self):
        self.base_url = os.getenv("BACKEND_API_URL", "http://localhost:8000")
    
    def query(self, query_text: str, context: Optional[list] = None) -> dict:
        """Send query to backend"""
        try:
            response = requests.post(
                f"{self.base_url}/api/query",
                json={"query": query_text, "context": context},
                timeout=35
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            return {
                "status": "error",
                "error": {
                    "code": "CONNECTION_ERROR",
                    "message": f"Failed to connect to backend: {str(e)}"
                }
            }
    
    def health_check(self) -> dict:
        """Check backend health"""
        try:
            response = requests.get(f"{self.base_url}/api/health", timeout=5)
            return response.json()
        except:
            return {"status": "unhealthy"}
    
    def get_examples(self) -> dict:
        """Get example queries"""
        try:
            response = requests.get(f"{self.base_url}/api/examples", timeout=5)
            return response.json()
        except:
            return {"examples": []}
```

**Checklist**:
- [ ] Create APIClient class
- [ ] Implement query method
- [ ] Implement health_check method
- [ ] Implement get_examples method
- [ ] Add error handling for network issues
- [ ] Add timeout configuration
- [ ] Test connectivity with backend

**Acceptance Criteria**:
- Can successfully call backend endpoints
- Errors handled gracefully
- Timeouts prevent hanging

---

#### Task 2.1.3: Streamlit Main App
**Priority**: P1  
**Estimate**: 4 hours  
**Dependencies**: 2.1.2

**Files to Create**:
- `frontend/src/app.py`

**Implementation**:
```python
import streamlit as st
from services.api_client import APIClient
from components.visualization import render_chart
from datetime import datetime

# Page config
st.set_page_config(
    page_title="SQL Query Chatbot",
    page_icon="💬",
    layout="wide"
)

# Initialize
if "messages" not in st.session_state:
    st.session_state.messages = []

if "api_client" not in st.session_state:
    st.session_state.api_client = APIClient()

# Title
st.title("💬 Flight Data Chatbot")
st.caption("Ask questions about flight data in natural language")

# Check backend health
health = st.session_state.api_client.health_check()
if health.get("status") != "healthy":
    st.error("⚠️ Backend service unavailable. Please start the backend server.")
    st.stop()

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])
        if message.get("visualization"):
            render_chart(message["visualization"])

# Chat input
if prompt := st.chat_input("Ask a question about flight data..."):
    # Add user message
    st.session_state.messages.append({
        "role": "user",
        "content": prompt,
        "timestamp": datetime.now()
    })
    
    with st.chat_message("user"):
        st.write(prompt)
    
    # Get response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = st.session_state.api_client.query(prompt)
            
            if response["status"] == "success":
                st.write(response["answer"])
                
                # Show visualization if available
                if response.get("visualization") and response["visualization"]["type"] != "none":
                    render_chart(response["visualization"])
                
                # Add to messages
                st.session_state.messages.append({
                    "role": "assistant",
                    "content": response["answer"],
                    "visualization": response.get("visualization"),
                    "timestamp": datetime.now()
                })
            else:
                error_msg = response.get("error", {}).get("message", "Unknown error")
                st.error(f"Error: {error_msg}")

# Sidebar with examples
with st.sidebar:
    st.header("Example Queries")
    examples = st.session_state.api_client.get_examples()
    
    for category in examples.get("examples", []):
        st.subheader(category["category"])
        for query in category["queries"]:
            if st.button(query, key=query):
                st.session_state.messages.append({
                    "role": "user",
                    "content": query
                })
                st.rerun()
```

**Checklist**:
- [ ] Create main Streamlit app
- [ ] Implement session state management
- [ ] Implement chat message display
- [ ] Implement chat input handling
- [ ] Add health check on startup
- [ ] Add sidebar with example queries
- [ ] Add loading indicators
- [ ] Test user interaction flow

**Acceptance Criteria**:
- Chat interface displays properly
- Messages appear in correct order
- Input/output works as expected
- Examples clickable in sidebar

---

#### Task 2.1.4: Visualization Components
**Priority**: P2  
**Estimate**: 3 hours  
**Dependencies**: 2.1.3

**Files to Create**:
- `frontend/src/components/visualization.py`

**Implementation**:
```python
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd

def render_chart(viz_data: dict):
    """Render visualization based on type"""
    
    viz_type = viz_data.get("type")
    data = viz_data.get("data", {})
    config = viz_data.get("config", {})
    
    if viz_type == "none" or not data:
        return
    
    if viz_type == "bar":
        fig = px.bar(
            x=data.get("x", []),
            y=data.get("y", []),
            title=config.get("title", ""),
            labels={
                "x": config.get("x_label", ""),
                "y": config.get("y_label", "")
            }
        )
        st.plotly_chart(fig, use_container_width=True)
    
    elif viz_type == "line":
        fig = px.line(
            x=data.get("x", []),
            y=data.get("y", []),
            title=config.get("title", ""),
            labels={
                "x": config.get("x_label", ""),
                "y": config.get("y_label", "")
            }
        )
        st.plotly_chart(fig, use_container_width=True)
    
    elif viz_type == "pie":
        fig = px.pie(
            names=data.get("labels", []),
            values=data.get("values", []),
            title=config.get("title", "")
        )
        st.plotly_chart(fig, use_container_width=True)
    
    elif viz_type == "table":
        df = pd.DataFrame(data)
        st.dataframe(df, use_container_width=True)
```

**Checklist**:
- [ ] Implement bar chart rendering
- [ ] Implement line chart rendering
- [ ] Implement pie chart rendering
- [ ] Implement table rendering
- [ ] Add proper titles and labels
- [ ] Make charts responsive
- [ ] Test with sample data for each type

**Acceptance Criteria**:
- All chart types render correctly
- Charts are interactive
- Responsive to container width

---

## Phase 3: Testing (Priority: P1)

### 3.1 Backend Tests

#### Task 3.1.1: Unit Tests
**Priority**: P1  
**Estimate**: 4 hours  
**Dependencies**: 1.6.2

**Files to Create**:
- `backend/tests/conftest.py`
- `backend/tests/unit/test_security.py`
- `backend/tests/unit/test_visualization.py`
- `backend/tests/unit/test_sql_agent.py`

**Checklist**:
- [ ] Create pytest fixtures
- [ ] Write security function tests
- [ ] Write visualization selection tests
- [ ] Write SQL agent tests (mocked)
- [ ] Achieve 80%+ coverage
- [ ] All tests pass

**Acceptance Criteria**:
- All unit tests pass
- Coverage >= 80%
- Tests are isolated and fast

---

#### Task 3.1.2: Integration Tests
**Priority**: P1  
**Estimate**: 3 hours  
**Dependencies**: 1.6.2

**Files to Create**:
- `backend/tests/integration/test_api_endpoints.py`
- `backend/tests/integration/test_agent_workflow.py`

**Checklist**:
- [ ] Test /api/query endpoint end-to-end
- [ ] Test /api/health endpoint
- [ ] Test /api/schema endpoint
- [ ] Test with real database
- [ ] Test error scenarios
- [ ] All tests pass

**Acceptance Criteria**:
- Integration tests pass with real backend
- Database interactions work correctly
- Errors handled properly

---

#### Task 3.1.3: Security Tests
**Priority**: P1  
**Estimate**: 2 hours  
**Dependencies**: 1.6.2

**Files to Create**:
- `backend/tests/security/test_sql_injection.py`
- `backend/tests/security/test_prompt_injection.py`

**Checklist**:
- [ ] Test SQL injection patterns (OWASP top 10)
- [ ] Test prompt injection patterns
- [ ] Verify all attacks blocked
- [ ] Test edge cases
- [ ] All security tests pass

**Acceptance Criteria**:
- 100% of injection attempts blocked
- No vulnerabilities in security layer
- Tests cover OWASP top patterns

---

## Phase 4: DevOps & Polish (Priority: P3)

### 4.1 Development Tools

#### Task 4.1.1: Pre-commit Hooks
**Priority**: P3  
**Estimate**: 1 hour  
**Dependencies**: None

**Files to Create**:
- `.pre-commit-config.yaml`

**Checklist**:
- [ ] Configure black formatter
- [ ] Configure pylint
- [ ] Configure flake8
- [ ] Configure mypy
- [ ] Configure bandit
- [ ] Configure detect-secrets
- [ ] Test pre-commit runs

**Acceptance Criteria**:
- All hooks run on commit
- Code quality enforced automatically

---

#### Task 4.1.2: Docker Configuration
**Priority**: P3  
**Estimate**: 2 hours  
**Dependencies**: 1.6.1, 2.1.3

**Files to Create**:
- `backend/Dockerfile`
- `frontend/Dockerfile`
- `docker-compose.yml`

**Checklist**:
- [ ] Create backend Dockerfile
- [ ] Create frontend Dockerfile
- [ ] Create docker-compose.yml
- [ ] Test build process
- [ ] Test running containers
- [ ] Document Docker usage

**Acceptance Criteria**:
- Containers build successfully
- Services communicate properly
- Docker compose starts full stack

---

## Summary

### Critical Path (Must Complete)
1. Backend infrastructure (1.1, 1.2, 1.3)
2. SQL Agent (1.4)
3. FastAPI routes (1.6)
4. Frontend app (2.1.1-2.1.3)
5. Core tests (3.1)

### Nice to Have
- Visualization service (1.5) - can default to tables
- Visualization components (2.1.4) - can be added later
- Docker setup (4.1.2) - for deployment
- Pre-commit hooks (4.1.1) - for code quality

### Total Estimate
- **Critical Path**: ~30 hours
- **Full Implementation**: ~40 hours
- **With Polish**: ~45 hours

### Next Steps
1. Start with Task 1.1.1 (Project Setup)
2. Work through tasks sequentially
3. Test each component before moving on
4. Create PR when P1 tasks complete
