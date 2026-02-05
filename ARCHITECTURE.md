# SQL Agent Architecture

## System Overview

The SQL Agent is a natural language interface for querying flight data. It uses a client-server architecture with an LLM-powered agent on the backend that converts natural language to SQL, executes queries, and generates visualizations.

## High-Level Architecture Diagram

```mermaid
graph TB
    User["👤 User"]
    UI["🎨 Streamlit UI<br/>Frontend<br/>localhost:8501"]
    Client["📡 API Client<br/>Python requests<br/>Timeout: 300s"]
    
    LB["⚙️ FastAPI<br/>Backend<br/>localhost:8000"]
    Auth["🔐 Authentication<br/>Service Account<br/>GCP Credentials"]
    
    Agent["🤖 SQL Agent<br/>LangChain<br/>ReAct Pattern"]
    Tools["🔧 Agent Tools<br/>Database Query<br/>DB Schema"]
    
    DB[(📊 SQLite<br/>flight.db<br/>hflights table)]
    
    LLM["🧠 Vertex AI<br/>gemini-2.5-flash-lite<br/>Endpoint: aiplatform-<br/>genai1.p.googleapis.com"]
    
    VizEngine["📈 Visualization<br/>Engine<br/>Plotly Express"]
    
    User -->|1. Natural Language| UI
    UI -->|2. Query Request| Client
    Client -->|3. REST Call<br/>POST /api/query| LB
    
    LB -->|4. Auth Setup| Auth
    Auth -->|5. Access Token| LLM
    
    LB -->|6. Create Agent| Agent
    Agent -->|7. Use Tools| Tools
    Tools -->|8. SQL Query| DB
    DB -->|9. Results<br/>Raw Data| Agent
    
    Agent -->|10. Analyze Results| VizEngine
    VizEngine -->|11. Chart Config| LB
    
    LB -->|12. Response<br/>QueryResponse| Client
    Client -->|13. Display Data| UI
    UI -->|14. Render Visualization| User
    
    Agent -->|15. LLM Calls<br/>Thought/Action/Observation| LLM
    LLM -->|16. Response| Agent
    
    style UI fill:#e1f5ff
    style LB fill:#f3e5f5
    style Agent fill:#fce4ec
    style LLM fill:#fff3e0
    style DB fill:#e8f5e9
    style VizEngine fill:#f1f8e9
    style Auth fill:#ede7f6
```

## Component Details

### 1. Frontend (Streamlit)
**Location**: `frontend/`

**Purpose**: User-facing chat interface

**Key Components**:
- `src/app.py` - Main Streamlit application
  - Chat message history management
  - Input handling with example queries
  - Visualization rendering with Plotly
  - Session state management
  
- `src/services/api_client.py` - HTTP API communication
  - Request/response handling
  - Error management
  - 300-second timeout for long-running queries
  
- `src/components/` - UI components
  - Chat interface
  - Chart rendering (bar, line, pie, table)
  - Loading states and error displays

**Key Features**:
- Stores conversation history
- Example queries for quick start
- Real-time chart rendering
- Error messaging
- Loading indicators during processing

### 2. Backend API (FastAPI)
**Location**: `backend/src/api/`

**Purpose**: REST API endpoint handler

**Key Files**:
- `routes.py` - Request handlers
  - `POST /api/query` - Process natural language queries
  - `GET /api/health` - Health check
  - Request validation and response formatting

**Request/Response Models** (`backend/src/models/`):
```python
QueryRequest:
  - query: str          # Natural language question
  - session_id: str     # Session tracking
  - stream: bool        # Response streaming flag

QueryResponse:
  - status: str         # "success" or "error"
  - answer: str         # Plain text answer
  - sql_query: str      # Generated SQL (if applicable)
  - visualization: {    # Chart data (if applicable)
      - type: str       # "bar", "line", "pie", "table"
      - data: []        # Plotly-compatible data structure
      - config: {}      # Chart configuration
    }
  - execution_time_ms: int
  - error_message: str  # Error details if failed
```

### 3. SQL Agent (LangChain)
**Location**: `backend/src/services/sql_agent.py`

**Purpose**: Core LLM-powered query processing

**Architecture**:
```
Natural Language Input
        ↓
[Agent Reasoning Loop]
  ├─ Thought: Plan next action
  ├─ Action: Choose tool (db_query, db_schema, db_info)
  ├─ Tool Execution: Run selected tool
  ├─ Observation: Analyze results
  ├─ Refine: Adjust approach if needed
  └─ Repeat until: Final answer generated
        ↓
[Post-Processing]
  ├─ Extract SQL query from execution history
  ├─ Convert results to DataFrame
  └─ Analyze for visualization opportunity
        ↓
[Response Generation]
  ├─ Format answer text
  ├─ Attach visualization metadata
  └─ Return QueryResponse
```

**Key Features**:
- **Tool Access**: Three SQLDatabase tools
  - `db_query(sql)` - Execute SQL and return results
  - `db_schema` - Get table schemas
  - `db_info` - Get database information
  
- **LLM Powered**: ChatVertexAI model
  - Model: `gemini-2.5-flash-lite`
  - Temperature: 0.0 (deterministic)
  - Max iterations: 15
  - Automatic parsing error retry: enabled
  
- **SQL Extraction**: Wrapper mechanism
  - Intercepts `db.run()` calls during execution
  - Captures executed SQL in `self.last_sql_query`
  - Enables visualization without re-executing query
  
- **DataFrame Processing**:
  - Converts raw SQLite results to pandas DataFrame
  - Handles multi-row/column results
  - Supports scalar value detection
  
- **Visualization Analysis**:
  - Integrates with VisualizationService
  - Recommends chart type based on data structure
  - Generates Plotly-compatible configuration

### 4. Database (SQLite)
**Location**: `data/flight.db`

**Table**: `hflights`
```sql
Columns:
  - Year, Month, DayofMonth, DayOfWeek
  - DepTime, ArrTime
  - UniqueCarrier (airline code)
  - DepDelay, ArrDelay
  - Distance
  - Origin, Destination (airport codes)
  - ... and more
```

**Purpose**:
- Stores flight delay and route data
- Accessed via LangChain SQLDatabase utility
- Direct sqlite3 access for raw data extraction

### 5. Vertex AI / LLM Service
**Location**: GCP Project (Vertex AI API)

**Configuration**:
- **Service Account**: GCP service account with Vertex AI permissions
- **Endpoint**: `aiplatform-genai1.p.googleapis.com` (VPC-SC compliant)
- **Location**: Global region with project override
- **Model**: `gemini-2.5-flash-lite`
- **Authentication**: Access token from service account credentials

**VPC Service Controls**:
The endpoint is configured to work within organizational VPC-SC policies:
- Uses VPC-SC compliant endpoint (genai1 not generativelanguage)
- Project override for cross-project access
- Global location specification
- Access token generation on each request

### 6. Visualization Engine
**Location**: `backend/src/services/visualization.py`

**Purpose**: Analyze query results and generate chart configurations

**Supported Chart Types**:
1. **Bar Chart**: Categorical comparisons
   - X-axis: Categories
   - Y-axis: Numeric values
   - Use case: "Top airlines by delay"

2. **Line Chart**: Time series or trend data
   - X-axis: Time or sequence
   - Y-axis: Numeric values
   - Use case: "Delays by month"

3. **Pie Chart**: Part-to-whole ratios
   - Segments: Categories with percentages
   - Use case: "Market share by airline"

4. **Table**: Detailed data view
   - Rows: Data records
   - Columns: Attributes
   - Use case: "Show all flights from Houston"

**Analysis Process**:
1. Examine DataFrame structure (rows, columns, data types)
2. Apply chart selection heuristics
3. Generate Plotly Express configuration
4. Return visualization metadata

## Data Flow Diagrams

### Query Processing Flow

```
┌─────────────────────────────────────────────────────────────────┐
│ 1. USER SUBMITS QUERY                                           │
│ "What is the average delay by airline?"                         │
└──────────────────────────┬──────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│ 2. FRONTEND SENDS REQUEST                                       │
│ POST /api/query { query: "...", session_id: "...", stream: ... }│
└──────────────────────────┬──────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│ 3. BACKEND AUTHENTICATES                                        │
│ Load GCP service account credentials → Generate access token    │
└──────────────────────────┬──────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│ 4. CREATE SQL AGENT                                             │
│ Initialize ChatVertexAI with LLM tools                          │
└──────────────────────────┬──────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│ 5. AGENT REASONING LOOP (up to 15 iterations)                  │
│ ┌──────────────────────────────────────────────────────────┐   │
│ │ A. THOUGHT: "I need to query delays grouped by airline"  │   │
│ │ B. ACTION: db_query_tool(sql)                           │   │
│ │ C. Wrapped db.run() captures: "SELECT UniqueCarrier...  │   │
│ │ D. OBSERVATION: Results received                         │   │
│ │ E. REFINE: Format answer                                │   │
│ │ F. REPEAT: Until final answer reached                   │   │
│ └──────────────────────────────────────────────────────────┘   │
└──────────────────────────┬──────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│ 6. SQL EXTRACTION & DATA PROCESSING                            │
│ ├─ Extract SQL from execution history                          │
│ ├─ Direct sqlite3.execute() for raw results                    │
│ ├─ Convert to pandas DataFrame                                 │
│ └─ Handle multi-row/column scenarios                           │
└──────────────────────────┬──────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│ 7. VISUALIZATION ANALYSIS                                       │
│ ├─ Examine DataFrame structure                                 │
│ ├─ Detect chart type (bar chart likely)                        │
│ ├─ Generate Plotly Express config                              │
│ └─ Create visualization metadata                               │
└──────────────────────────┬──────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│ 8. RETURN RESPONSE                                              │
│ QueryResponse {                                                 │
│   status: "success",                                            │
│   answer: "Average delay by airline: ...",                      │
│   sql_query: "SELECT UniqueCarrier, AVG(DepDelay)...",         │
│   visualization: {                                              │
│     type: "bar",                                                │
│     data: [...],                                                │
│     config: {...}                                               │
│   },                                                            │
│   execution_time_ms: 2340                                       │
│ }                                                               │
└──────────────────────────┬──────────────────────────────────────┘
                           ↓
┌─────────────────────────────────────────────────────────────────┐
│ 9. FRONTEND RENDERS RESULT                                      │
│ ├─ Display chat message                                        │
│ ├─ Render bar chart with Plotly                                │
│ └─ Add to conversation history                                 │
└─────────────────────────────────────────────────────────────────┘
```

### Error Handling Flow

```
┌──────────────────────────┐
│ Query Processing Error   │
└───────┬──────────────────┘
        ↓
    ┌─────────────────────────────────────┐
    │ Error Type?                         │
    └─────────────────────────────────────┘
        │       │           │          │
        ↓       ↓           ↓          ↓
    VPC-SC  Parse  Database  Auth
    Error   Error  Error     Error
        │       │           │          │
        ├───────┼───────────┼──────────┤
        │       └─ Retry    │          │
        │         LLM       │          │
        │       (automatic) │          │
        ↓                   ↓          ↓
    ┌──────────────────────────────────────────────┐
│ Return Error Response                         │
│ status: "error"                               │
│ answer: "I encountered an error: ..."         │
│ error_message: "Detailed error description"   │
└──────────────────────────────────────────────────┘
```

## Technology Stack

### Backend
- **Framework**: FastAPI (modern async API framework)
- **LLM Integration**: LangChain with Vertex AI ChatVertexAI
- **Database**: SQLite with SQLAlchemy ORM
- **Data Processing**: pandas DataFrames
- **Visualization**: Plotly Express (Python backend)
- **Authentication**: GCP service account credentials
- **API Docs**: Swagger/OpenAPI at `/docs`

### Frontend
- **Framework**: Streamlit (rapid UI development)
- **HTTP Client**: Python requests library
- **Visualization**: Plotly (rendering in frontend)
- **Styling**: Streamlit built-in components
- **Session Management**: Streamlit session_state

### Infrastructure
- **LLM Provider**: Google Cloud Vertex AI
- **Model**: Gemini 2.5 Flash Lite
- **Security**: VPC Service Controls compliant
- **Containerization**: Docker (Dockerfiles included)
- **Version Control**: GitHub

## Deployment Architecture

```
┌──────────────────────────────────────────────────┐
│           Docker Host / VM                       │
│                                                  │
│  ┌───────────────────────────────────────────┐  │
│  │   Backend Container                       │  │
│  │   - FastAPI app (localhost:8000)          │  │
│  │   - Port 8000 exposed                     │  │
│  │   - Volume: credentials/                  │  │
│  │   - Env: GCP credentials path             │  │
│  └───────────────────────────────────────────┘  │
│                                                  │
│  ┌───────────────────────────────────────────┐  │
│  │   Frontend Container                      │  │
│  │   - Streamlit app (localhost:8501)        │  │
│  │   - Port 8501 exposed                     │  │
│  │   - Env: BACKEND_URL=http://backend:8000 │  │
│  └───────────────────────────────────────────┘  │
│                                                  │
│  ┌───────────────────────────────────────────┐  │
│  │   Data Volume                             │  │
│  │   - flight.db (SQLite)                    │  │
│  │   - Shared between containers             │  │
│  └───────────────────────────────────────────┘  │
└──────────────────────────────────────────────────┘
         ↕              ↕              ↕
    Port 8000      Port 8501     (Internal)
         ↕              ↕
    Backend API   Frontend UI
```

## Security Architecture

```
┌─────────────────────────────────────────────────┐
│            Security Layers                      │
├─────────────────────────────────────────────────┤
│                                                 │
│ 1. AUTHENTICATION (VPC-SC Compliant)           │
│    ├─ Service account credentials              │
│    ├─ Access token generation                  │
│    └─ Per-request authentication               │
│                                                 │
│ 2. SQL INJECTION PREVENTION                    │
│    ├─ LangChain parameterized queries          │
│    ├─ SQLDatabase tool validation              │
│    └─ Schema-based query constraints           │
│                                                 │
│ 3. PROMPT INJECTION PREVENTION                 │
│    ├─ System prompt guidelines                 │
│    ├─ Tool descriptions (not user input)       │
│    └─ LLM guard rails                          │
│                                                 │
│ 4. INPUT VALIDATION                            │
│    ├─ Pydantic models for request validation   │
│    ├─ String sanitization                      │
│    └─ Rate limiting potential (future)         │
│                                                 │
│ 5. VPC SERVICE CONTROLS                        │
│    ├─ Endpoint: aiplatform-genai1.p.gc...     │
│    ├─ Global region with project override      │
│    └─ Organizational policy compliance         │
│                                                 │
└─────────────────────────────────────────────────┘
```

## Performance Characteristics

### Latency Profile
- **Typical Query**: 2-5 seconds
  - Authentication: ~200ms
  - LLM reasoning: ~1.5-3 seconds
  - Database query: ~100-500ms
  - Visualization analysis: ~100-200ms
  
- **Slow Queries**: 10-30 seconds
  - Complex joins
  - Multiple agent iterations
  - Large result sets
  
- **Frontend Timeout**: 300 seconds (5 minutes)
  - Handles exceptionally slow queries
  - Prevents premature disconnections

### Scalability Considerations
- **LLM Rate Limits**: Vertex AI quotas per project
- **Database**: SQLite suitable for current data size (~100K+ rows)
- **Concurrent Users**: Limited by LLM API rate limits
- **Visualization**: Performed in-memory (DataFrames)

## File Structure

```
sql-agent/
├── backend/
│   ├── src/
│   │   ├── api/
│   │   │   └── routes.py              # FastAPI endpoints
│   │   ├── services/
│   │   │   ├── sql_agent.py           # LangChain agent (463+ lines)
│   │   │   ├── visualization.py       # Chart recommendation engine
│   │   │   └── database.py            # SQLite connection
│   │   ├── models/
│   │   │   └── schemas.py             # Pydantic models
│   │   ├── utils/
│   │   │   ├── auth.py               # GCP auth helpers
│   │   │   ├── security.py           # Security utilities
│   │   │   └── logging.py            # Logging setup
│   │   └── main.py                    # FastAPI app initialization
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   ├── Dockerfile
│   ├── .env.example
│   └── tests/
│
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── chat.py                # Chat interface
│   │   │   └── visualizations.py      # Chart rendering
│   │   ├── services/
│   │   │   └── api_client.py          # API communication (300s timeout)
│   │   ├── app.py                     # Main Streamlit app
│   │   └── config.py                  # Configuration
│   ├── requirements.txt
│   ├── .env.example
│   └── Dockerfile
│
├── data/
│   └── flight.db                      # SQLite database (hflights table)
│
├── README.md                          # Quick start guide
├── ARCHITECTURE.md                    # This file
├── BUILD_GUIDE.md                     # Step-by-step build guide
├── SPECKIT_GUIDE.md                   # SpecKit code generation guide
└── docker-compose.yml                 # Multi-container orchestration
```

## Development Workflow

### 1. Local Development
```bash
# Terminal 1: Backend
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env
# Edit .env with your GCP credentials
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Terminal 2: Frontend
cd frontend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
streamlit run src/app.py
```

### 2. Testing
```bash
# Backend tests
cd backend
pytest tests/ -v --cov=src

# Frontend can be tested manually or with playwright
```

### 3. Deployment
```bash
# Using Docker Compose
docker-compose up -d

# Or individual containers
docker build -t sql-agent-backend ./backend
docker build -t sql-agent-frontend ./frontend
docker run -d -p 8000:8000 sql-agent-backend
docker run -d -p 8501:8501 sql-agent-frontend
```

## Integration Points

### Frontend ↔ Backend
- **Protocol**: HTTP/REST
- **Endpoint**: `POST /api/query`
- **Format**: JSON
- **Timeout**: 300 seconds
- **Authentication**: None (internal service, can be added)

### Backend ↔ Vertex AI
- **Protocol**: HTTPS (gRPC under the hood)
- **Endpoint**: `aiplatform-genai1.p.googleapis.com`
- **Authentication**: GCP service account access token
- **Model**: `projects/{project_id}/locations/global/models/gemini-2.5-flash-lite`
- **Auth Header**: `Authorization: Bearer {access_token}`

### Backend ↔ SQLite
- **Protocol**: File-based (local)
- **Connection**: sqlite3 direct and SQLAlchemy
- **Transactions**: Implicit for queries
- **Concurrency**: Limited (SQLite limitation)

## Monitoring & Observability

### Current Implementation
- **Execution Time**: Tracked in QueryResponse
- **Error Logging**: Python logging module
- **LLM Calls**: Captured in agent execution history
- **SQL Queries**: Extracted from agent execution

### Recommended Enhancements
- **Structured Logging**: JSON format for log aggregation
- **Distributed Tracing**: OpenTelemetry integration
- **Metrics**: Prometheus metrics for:
  - Query latency
  - Success/error rates
  - LLM token usage
  - Database performance
- **Alerting**: CloudWatch or similar for:
  - High error rates
  - Slow queries
  - API availability

## Future Enhancements

1. **Multi-Database Support**: PostgreSQL, MySQL, etc.
2. **Advanced Caching**: Query result caching
3. **User Authentication**: OAuth 2.0 / OpenID Connect
4. **Rate Limiting**: API quota management
5. **Conversation Context**: Multi-turn conversation history
6. **Custom Functions**: User-defined SQL functions
7. **Data Export**: CSV, JSON download
8. **Scheduled Queries**: Query scheduling and notifications
9. **Analytics Dashboard**: Admin analytics
10. **Model Switching**: Support multiple LLM providers

## References

- **LangChain SQL Agent**: https://js.langchain.com/docs/guides/sql_database/
- **Vertex AI Gemini**: https://cloud.google.com/vertex-ai/docs/generative-ai/
- **FastAPI**: https://fastapi.tiangolo.com/
- **Streamlit**: https://docs.streamlit.io/
- **Plotly**: https://plotly.com/python/
- **SQLAlchemy**: https://docs.sqlalchemy.org/
