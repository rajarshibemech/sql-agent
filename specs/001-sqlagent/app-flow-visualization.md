# SQL Query Chatbot - Application Flow Visualization

## 1. System Architecture Overview

```mermaid
graph TB
    subgraph "Frontend - Streamlit"
        UI[Chat Interface]
        Input[Query Input]
        Display[Message Display]
        Viz[Visualization Renderer]
        Examples[Example Queries Sidebar]
    end

    subgraph "Backend - FastAPI"
        API[API Routes]
        Health[Health Check]
        Schema[Schema Endpoint]
        ExamplesAPI[Examples Endpoint]
    end

    subgraph "Core Services"
        Agent[SQL Agent Service]
        VizService[Visualization Service]
        DB[Database Service]
    end

    subgraph "LangChain Layer"
        LLM[Google Gemini LLM]
        SQLAgent[LangChain SQL Agent]
        Tools[SQL Database Tools]
    end

    subgraph "Data Layer"
        SQLite[(SQLite - flight.db)]
    end

    subgraph "Security & Validation"
        Security[Input Sanitization]
        Validation[SQL Validation]
        PromptCheck[Prompt Injection Detection]
    end

    UI --> Input
    Input --> API
    Examples --> Input

    API --> Security
    Security --> PromptCheck
    PromptCheck --> Agent

    Agent --> SQLAgent
    SQLAgent --> LLM
    SQLAgent --> Tools
    Tools --> DB
    DB --> SQLite

    Agent --> Validation
    Validation --> DB

    API --> VizService
    API --> Health
    API --> ExamplesAPI
    API --> Schema

    DB --> API
    Agent --> API
    VizService --> API

    API --> Display
    API --> Viz
    Display --> UI
    Viz --> UI

    style UI fill:#e1f5ff
    style API fill:#fff3e0
    style Agent fill:#f3e5f5
    style SQLite fill:#e8f5e9
    style Security fill:#ffebee
```

## 2. Request-Response Flow (Sequence Diagram)

```mermaid
sequenceDiagram
    actor User
    participant UI as Streamlit UI
    participant API as FastAPI Backend
    participant Security as Security Layer
    participant Agent as SQL Agent Service
    participant LLM as Google Gemini
    participant DB as SQLite Database
    participant Viz as Visualization Service

    User->>UI: Enter natural language query
    UI->>UI: Add to session state
    UI->>API: POST /query

    API->>Security: Sanitize input
    Security->>Security: Check prompt injection
    Security-->>API: Clean query

    API->>Agent: query(clean_query)

    Agent->>LLM: Convert to SQL prompt
    LLM-->>Agent: Generated SQL query

    Agent->>Security: Validate SQL (SELECT only)
    Security-->>Agent: SQL validated

    Agent->>DB: Execute SQL query
    DB-->>Agent: Query results

    Agent->>LLM: Format results as answer
    LLM-->>Agent: Natural language response

    Agent-->>API: {answer, sql_query, data}

    API->>Viz: Analyze result data
    Viz-->>API: Visualization spec (if applicable)

    API-->>UI: QueryResponse JSON

    UI->>UI: Display answer text
    UI->>UI: Render visualization (if present)
    UI->>UI: Show SQL in expander
    UI->>UI: Add to message history

    UI-->>User: Display complete response
```

## 3. Detailed Query Processing Flow

```mermaid
flowchart TD
    Start([User submits query]) --> Input[Query Input]

    Input --> Health{Backend<br/>healthy?}
    Health -->|No| Error1[Display error:<br/>Backend unavailable]
    Health -->|Yes| AddMsg[Add to message history]

    AddMsg --> Display1[Display user message]
    Display1 --> Spinner[Show 'Thinking...' spinner]

    Spinner --> Sanitize[Sanitize input text]
    Sanitize --> InjectionCheck{Prompt<br/>injection<br/>detected?}

    InjectionCheck -->|Yes| Error2[Return error:<br/>Suspicious patterns]
    InjectionCheck -->|No| InitAgent[Initialize SQL Agent]

    InitAgent --> AuthCheck{Auth<br/>method?}
    AuthCheck -->|API Key| UseGemini[Use ChatGoogleGenerativeAI]
    AuthCheck -->|Service Account| UseVertex[Use ChatVertexAI]

    UseGemini --> CreateAgent[Create LangChain SQL Agent]
    UseVertex --> CreateAgent

    CreateAgent --> RunAgent[Agent.run with query]

    RunAgent --> LLMProcess[LLM converts to SQL]
    LLMProcess --> ValidateSQL{SQL<br/>valid?}

    ValidateSQL -->|No| Retry{Retry<br/>count < 3?}
    ValidateSQL -->|Yes| CheckSelect{SELECT<br/>only?}

    CheckSelect -->|No| Error3[Return error:<br/>Invalid SQL operation]
    CheckSelect -->|Yes| ExecuteSQL[Execute SQL on SQLite]

    ExecuteSQL --> SQLSuccess{Success?}
    SQLSuccess -->|No| Retry
    SQLSuccess -->|Yes| FormatResult[LLM formats results]

    Retry -->|Yes| Wait[Wait 2 seconds]
    Wait --> RunAgent
    Retry -->|No| Error4[Return error:<br/>All retries failed]

    FormatResult --> CheckViz{Results<br/>suitable for<br/>visualization?}

    CheckViz -->|Yes| GenViz[Generate visualization spec]
    CheckViz -->|No| Response1[Create response JSON]

    GenViz --> Response2[Create response with viz]

    Response1 --> DisplayAnswer[Display answer text]
    Response2 --> DisplayAnswer

    DisplayAnswer --> HasViz{Has<br/>visualization?}
    HasViz -->|Yes| RenderViz[Render chart with Plotly]
    HasViz -->|No| ShowSQL

    RenderViz --> ShowSQL[Show SQL in expander]
    ShowSQL --> ShowTime[Show execution time]
    ShowTime --> SaveMsg[Save to message history]

    SaveMsg --> End([Response complete])

    Error1 --> End
    Error2 --> DisplayError[Display error message]
    Error3 --> DisplayError
    Error4 --> DisplayError
    DisplayError --> End

    style Start fill:#4caf50
    style End fill:#4caf50
    style Error1 fill:#f44336
    style Error2 fill:#f44336
    style Error3 fill:#f44336
    style Error4 fill:#f44336
    style DisplayError fill:#f44336
    style ExecuteSQL fill:#2196f3
    style RenderViz fill:#ff9800
```

## 4. Data Flow Architecture

```mermaid
graph LR
    subgraph "User Layer"
        User[User Browser]
    end

    subgraph "Presentation Layer"
        ST[Streamlit App<br/>Port 8501]
        State[Session State<br/>messages history]
    end

    subgraph "API Layer"
        FA[FastAPI Server<br/>Port 8000]
        Routes[/query, /health,<br/>/examples, /schema]
    end

    subgraph "Business Logic"
        SQLAg[SQL Agent Service<br/>LangChain wrapper]
        VizSvc[Visualization Service<br/>Chart type detection]
        DBSvc[Database Service<br/>Connection manager]
    end

    subgraph "AI Layer"
        Gemini[Google Gemini 2.0<br/>or Vertex AI]
        LC[LangChain Agent<br/>zero-shot-react]
    end

    subgraph "Storage"
        DB[(SQLite<br/>flight.db<br/>hflights table)]
    end

    User -->|HTTP| ST
    ST -->|REST API| FA
    FA --> Routes
    Routes --> SQLAg
    Routes --> VizSvc
    Routes --> DBSvc

    SQLAg --> LC
    LC --> Gemini
    LC --> DBSvc
    DBSvc --> DB

    FA -->|JSON Response| ST
    ST -->|HTML/JS| User
    State -.->|Persists in session| ST

    style User fill:#e3f2fd
    style ST fill:#f3e5f5
    style FA fill:#fff3e0
    style Gemini fill:#e8f5e9
    style DB fill:#fce4ec
```

## 5. Component Interaction Map

```mermaid
graph TD
    subgraph "Frontend Components"
        AppPy[app.py<br/>Main Streamlit app]
        APIClient[api_client.py<br/>Backend communication]
        VizComp[visualization.py<br/>Chart rendering]
    end

    subgraph "Backend Routes"
        RoutesPy[routes.py<br/>API endpoints]
        MW[middleware.py<br/>CORS, logging]
    end

    subgraph "Backend Services"
        SQLAgentPy[sql_agent.py<br/>LangChain wrapper]
        VizPy[visualization.py<br/>Chart generation]
        DBPy[database.py<br/>DB connections]
    end

    subgraph "Backend Utils"
        SecPy[security.py<br/>Validation]
        LogPy[logger.py<br/>Logging]
    end

    subgraph "Models"
        QueryModel[query.py<br/>Pydantic models]
        VizModel[visualization.py<br/>Chart models]
    end

    AppPy --> APIClient
    APIClient --> RoutesPy
    AppPy --> VizComp

    RoutesPy --> SQLAgentPy
    RoutesPy --> VizPy
    RoutesPy --> DBPy
    RoutesPy --> SecPy

    SQLAgentPy --> DBPy
    SQLAgentPy --> SecPy
    SQLAgentPy --> LogPy

    RoutesPy --> QueryModel
    VizPy --> VizModel

    MW -.->|Wraps| RoutesPy

    style AppPy fill:#e1f5ff
    style APIClient fill:#e1f5ff
    style VizComp fill:#e1f5ff
    style SQLAgentPy fill:#fff3e0
    style SecPy fill:#ffebee
```

## 6. Error Handling Flow

```mermaid
flowchart TD
    Request[Incoming Request] --> TryCatch{Try Block}

    TryCatch -->|Success| Process[Process Query]
    TryCatch -->|Exception| CatchBlock[Catch Exception]

    Process --> AgentRun[Agent.run]
    AgentRun --> AgentTry{Agent Try}

    AgentTry -->|Success| Return[Return Success Response]
    AgentTry -->|Error| CheckRetry{Retry < 3?}

    CheckRetry -->|Yes| Wait[Wait 2s]
    Wait --> AgentRun
    CheckRetry -->|No| CatchBlock

    CatchBlock --> ErrorType{Error Type}

    ErrorType -->|ValueError| ValError[Validation Error<br/>400 status]
    ErrorType -->|Prompt Injection| InjError[Security Error<br/>Suspicious patterns]
    ErrorType -->|SQL Error| SQLError[Query Error<br/>500 status]
    ErrorType -->|Auth Error| AuthError[Authentication Error<br/>401 status]
    ErrorType -->|Timeout| TimeoutError[Timeout Error<br/>504 status]
    ErrorType -->|Other| GenError[Generic Error<br/>500 status]

    ValError --> LogError[Log Error]
    InjError --> LogError
    SQLError --> LogError
    AuthError --> LogError
    TimeoutError --> LogError
    GenError --> LogError

    LogError --> ErrorResponse[Create Error Response]
    ErrorResponse --> ReturnError[Return to Frontend]

    ReturnError --> DisplayUI[Display in Streamlit]
    Return --> DisplayUI

    DisplayUI --> UserSees[User Sees Result]

    style Request fill:#4caf50
    style Return fill:#4caf50
    style UserSees fill:#4caf50
    style CatchBlock fill:#f44336
    style LogError fill:#ff9800
```

## 7. Key Flow Highlights

### Initialization Flow
1. **App Startup**: Streamlit loads `app.py`
2. **Session State**: Initialize empty message history
3. **API Client**: Create `APIClient` instance
4. **Health Check**: Verify backend is running (`/health`)
5. **Load Examples**: Fetch example queries (`/examples`)

### Query Processing Flow
1. **User Input**: User types question or clicks example
2. **Frontend Validation**: Add to session state, display message
3. **API Request**: POST to `/query` endpoint
4. **Security Check**: Sanitize input, detect prompt injection
5. **Agent Initialization**: Load LLM (Gemini or Vertex AI)
6. **SQL Generation**: LangChain agent converts NL to SQL
7. **SQL Validation**: Ensure SELECT-only, validate syntax
8. **Database Query**: Execute on SQLite `hflights` table
9. **Result Formatting**: LLM formats results as natural language
10. **Visualization**: Determine if chart is appropriate
11. **Response Assembly**: Create JSON response with answer, SQL, viz
12. **Frontend Rendering**: Display text, chart, SQL expander
13. **History Update**: Save to session state for context

### Authentication Flow
1. **Check Environment**: Look for `GOOGLE_API_KEY`
2. **If API Key**: Use `ChatGoogleGenerativeAI`
3. **If Service Account**: Get access token, use `ChatVertexAI`
4. **Agent Creation**: Initialize LangChain SQL agent
5. **Ready**: Service ready to process queries

### Error Handling Flow
1. **Try-Catch Wrapper**: All routes wrapped in error handling
2. **Retry Logic**: Up to 3 attempts for transient failures
3. **Error Classification**: Distinguish validation, SQL, auth errors
4. **Logging**: Structured logs with context
5. **User Message**: Friendly error message displayed
6. **Details**: Technical details in expandable section

## 8. Data Model Flow

```mermaid
erDiagram
    USER ||--o{ MESSAGE : creates
    MESSAGE ||--|| QUERY_REQUEST : contains
    QUERY_REQUEST ||--|| QUERY_RESPONSE : returns
    QUERY_RESPONSE ||--o| VISUALIZATION : includes
    QUERY_RESPONSE ||--|| SQL_QUERY : references

    USER {
        string session_id
        datetime session_start
    }

    MESSAGE {
        string role
        string content
        datetime timestamp
        object visualization
        string sql_query
    }

    QUERY_REQUEST {
        string query
        object context
    }

    QUERY_RESPONSE {
        string status
        string answer
        string sql_query
        int execution_time_ms
        object visualization
        object error
    }

    VISUALIZATION {
        string chart_type
        array data
        object config
    }

    SQL_QUERY {
        string raw_sql
        array parameters
        int row_count
    }
```

## Flow Summary

This SQL Query Chatbot implements a multi-layered architecture:

1. **Presentation**: Streamlit provides an intuitive chat interface
2. **API**: FastAPI exposes RESTful endpoints for query processing
3. **Intelligence**: LangChain orchestrates LLM-powered SQL generation
4. **Security**: Multiple validation layers prevent injection attacks
5. **Data**: SQLite stores flight data in normalized schema
6. **Visualization**: Automatic chart generation based on result patterns

The system prioritizes security (read-only queries, input validation), performance (retry logic, connection pooling), and user experience (conversational responses, automatic visualizations).
