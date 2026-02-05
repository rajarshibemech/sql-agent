# Implementation Plan: Natural Language SQL Query Chatbot

**Branch**: `feature-sqlagent` | **Date**: 2026-02-03 | **Spec**: [spec.md](./spec.md)  
**Input**: Feature specification from `/specs/spec.md`

## Summary

Build a natural language SQL query chatbot that allows users to ask questions about flight data in plain English and receive text responses with automatic visualizations. The system uses a Streamlit frontend for the chat interface and a FastAPI backend with LangChain SQL agent for query processing. The SQL agent connects to an SQLite database (flight.db) containing flight information and generates appropriate visualizations based on query results.

**Technical Approach**: 
- Streamlit provides the chat UI with message display and visualization rendering
- FastAPI backend exposes REST endpoints for query processing
- LangChain SQL agent converts natural language to SQL using LLM
- Automatic visualization type detection based on result data structure
- No authentication required for MVP

## Technical Context

**Language/Version**: Python 3.10+  
**Primary Dependencies**: 
- Backend: FastAPI, LangChain, SQLAlchemy, OpenAI/Anthropic SDK, Pydantic
- Frontend: Streamlit, Plotly/Matplotlib, Requests
- Database: SQLite3

**Storage**: SQLite database at `/data/flight.db` with hflights table  
**Testing**: pytest, pytest-asyncio, pytest-cov for backend; Streamlit testing framework for frontend  
**Target Platform**: Local development environment, deployable to cloud (Docker)  
**Project Type**: Web application (frontend + backend)  
**Performance Goals**: 
- Query response time < 5 seconds (95th percentile)
- Support 10+ concurrent users
- Visualization rendering < 2 seconds
**Constraints**: 
- Max 1000 rows per query result
- 30-second query timeout
- SELECT-only SQL operations
- No authentication for MVP
**Scale/Scope**: 
- Single SQLite database (~200k flight records)
- 1 backend API service
- 1 frontend Streamlit app
- ~10-15 API endpoints
- ~5 visualization types

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

✅ **Security - Prompt Injection Protection**: 
- LangChain agent uses parameterized queries
- SQL validation to allow SELECT-only operations
- Input sanitization implemented
- Query result limits enforced

✅ **Code Quality - Linting**: 
- Black, Pylint, Flake8, isort configured
- Pre-commit hooks enabled
- Type hints with mypy validation

✅ **Vulnerability Management**: 
- Bandit for security scanning
- Safety/pip-audit for dependency checks
- Secrets detection with detect-secrets

⚠️ **Testing Requirements**: DISABLED FOR MVP
- Manual testing only during development
- Test infrastructure deferred to post-MVP
- Constitution allows this deviation for rapid iteration
- Security testing still required (SQL/prompt injection manual validation)

✅ **Observability**: 
- Structured logging for all queries
- Query execution tracking
- Error logging and monitoring

## Project Structure

### Documentation (this feature)

```text
.specify/specs/
├── plan.md              # This file
├── research.md          # Phase 0: LangChain SQL agent patterns, visualization libraries
├── data-model.md        # Phase 1: API contracts, data models
├── quickstart.md        # Phase 1: Setup and run instructions
├── contracts/           # Phase 1: API endpoint definitions
└── tasks.md             # Phase 2: Implementation task breakdown
```

### Source Code (repository root)

```text
sql-agent/
├── data/
│   └── flight.db                    # SQLite database
│
├── backend/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── main.py                  # FastAPI app entry point
│   │   ├── config.py                # Configuration (DB path, LLM keys, etc.)
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   ├── query.py             # QueryRequest, QueryResponse models
│   │   │   └── visualization.py    # Visualization data models
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── sql_agent.py         # LangChain SQL agent service
│   │   │   ├── visualization.py    # Visualization generation logic
│   │   │   └── database.py          # Database connection management
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── routes.py            # API route handlers
│   │   │   └── middleware.py        # CORS, logging middleware
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── security.py          # SQL validation, sanitization
│   │       └── logger.py            # Structured logging setup
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py              # Pytest fixtures
│   │   ├── unit/
│   │   │   ├── test_sql_agent.py
│   │   │   ├── test_visualization.py
│   │   │   └── test_security.py
│   │   ├── integration/
│   │   │   ├── test_api_endpoints.py
│   │   │   └── test_agent_workflow.py
│   │   └── security/
│   │       ├── test_sql_injection.py
│   │       └── test_prompt_injection.py
│   ├── requirements.txt             # Python dependencies
│   ├── requirements-dev.txt         # Development dependencies
│   ├── .pylintrc                    # Pylint configuration
│   ├── pyproject.toml               # Black, isort, mypy config
│   └── Dockerfile                   # Backend container
│
├── frontend/
│   ├── src/
│   │   ├── __init__.py
│   │   ├── app.py                   # Main Streamlit app
│   │   ├── components/
│   │   │   ├── __init__.py
│   │   │   ├── chat.py              # Chat message components
│   │   │   ├── input.py             # Query input component
│   │   │   └── visualization.py    # Chart rendering components
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   └── api_client.py        # Backend API client
│   │   └── utils/
│   │       ├── __init__.py
│   │       └── formatters.py        # Response formatting utilities
│   ├── tests/
│   │   ├── test_components.py
│   │   └── test_api_client.py
│   ├── requirements.txt
│   └── .streamlit/
│       └── config.toml              # Streamlit configuration
│
├── .github/
│   └── workflows/
│       ├── backend-ci.yml           # Backend testing pipeline
│       └── frontend-ci.yml          # Frontend testing pipeline
│
├── .pre-commit-config.yaml          # Pre-commit hooks config
├── docker-compose.yml               # Local development orchestration
├── README.md                        # Project overview and setup
├── setup.ipynb                      # Database setup notebook (existing)
└── .gitignore

```

**Structure Decision**: Selected Option 2 (Web application) with separated backend and frontend directories. This structure supports:
- Independent development and testing of backend/frontend
- Clear separation of concerns
- Easy deployment as separate services if needed
- Backend can be tested independently with API clients
- Frontend focuses purely on UI/UX with API integration

## Complexity Tracking

> No constitution violations - all complexity is justified and aligns with requirements.

**Architecture Justification**:
- **Separate Frontend/Backend**: Required for scalability and allows independent deployment
- **LangChain Framework**: Constitution mandates LangChain for agent orchestration; reduces complexity vs. building from scratch
- **Streamlit vs. React/Vue**: Streamlit chosen for rapid development and built-in visualization support; simpler than full JavaScript framework
- **FastAPI vs. Flask**: FastAPI provides automatic API documentation, async support, and better type safety with Pydantic
- **SQLite vs. PostgreSQL**: SQLite sufficient for MVP scale; simpler setup, no separate database server needed
