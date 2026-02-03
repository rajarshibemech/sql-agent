# SQL Query Chatbot - Natural Language Database Interface

A natural language interface for querying flight data using LangChain, FastAPI, and Streamlit.

## Features

- **Natural Language Queries**: Ask questions about flight data in plain English
- **Automatic Visualization**: Charts and graphs generated based on query results
- **Security-First**: SQL injection and prompt injection protection
- **Real-time Chat Interface**: Interactive Streamlit UI with conversation history
- **FastAPI Backend**: RESTful API with automatic documentation
- **LangChain Integration**: Powered by LangChain SQL agent with OpenAI

## Architecture

```
├── backend/          # FastAPI REST API
│   ├── src/
│   │   ├── models/       # Pydantic models
│   │   ├── services/     # SQL agent, database, visualization
│   │   ├── api/          # Route handlers
│   │   └── utils/        # Security, logging
│   └── tests/            # Unit, integration, security tests
│
├── frontend/         # Streamlit chat UI
│   └── src/
│       ├── components/   # Visualization components
│       ├── services/     # API client
│       └── app.py        # Main Streamlit app
│
└── data/             # SQLite database
    └── flight.db
```

## Prerequisites

- Python 3.10+
- OpenAI API key
- SQLite database with flight data

## Quick Start

### 1. Setup Backend

```bash
cd backend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt
pip install -r requirements-dev.txt

# Configure environment
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY

# Run backend
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at http://localhost:8000
- API Docs: http://localhost:8000/docs
- Health Check: http://localhost:8000/api/health

### 2. Setup Frontend

```bash
cd frontend

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Configure environment
cp .env.example .env
# Edit .env if backend URL is different

# Run frontend
streamlit run src/app.py
```

Frontend will be available at http://localhost:8501

## Example Queries

### Delays
- "What is the average departure delay?"
- "Which airline has the most delays?"
- "Show me average delays by month"

### Routes
- "How many flights from Houston to Dallas?"
- "What's the busiest destination?"
- "Show me all unique destinations"

### Airlines
- "Which airline has the most flights?"
- "Compare average delays for Southwest and United"
- "What carriers fly out of Houston?"

## Development

### Code Quality (Constitution Requirements)

```bash
cd backend

# Format code
black src/ tests/

# Lint code (minimum 8.0/10)
pylint src/

# Type checking
mypy src/

# Security scan
bandit -r src/

# Run tests with coverage (minimum 80%)
pytest tests/ -v --cov=src --cov-report=term-missing
```

### Pre-commit Hooks

```bash
# Install pre-commit hooks
pre-commit install

# Run hooks manually
pre-commit run --all-files
```

## Testing

### Run All Tests
```bash
cd backend
pytest tests/ -v
```

### Unit Tests
```bash
pytest tests/unit/ -v
```

### Integration Tests
```bash
pytest tests/integration/ -v
```

### Security Tests
```bash
pytest tests/security/ -v
```

### Coverage Report
```bash
pytest tests/ --cov=src --cov-report=html
open htmlcov/index.html
```

## Security Features

### SQL Injection Protection
- Parameterized queries via SQLAlchemy
- SQL validation (SELECT-only, LIMIT required)
- Dangerous keyword detection
- Input sanitization

### Prompt Injection Protection
- Pattern detection for malicious instructions
- System prompt hardening
- Role confusion prevention
- Output validation

## Constitution Compliance

This project follows strict governance principles:

1. ✅ **LangChain Agent Architecture**: Uses LangChain for SQL agent orchestration
2. ✅ **Security and Prompt Injection Protection**: Multi-layer security validation
3. ✅ **Code Quality and Linting**: PEP 8, type hints, 8.0+ pylint score
4. ✅ **Vulnerability Management**: Bandit, safety, detect-secrets
5. ✅ **Testing Requirements**: 80%+ coverage, unit + integration + security tests
6. ✅ **Observability**: Structured logging, metrics tracking

See [constitution.md](.specify/memory/constitution.md) for details.

## API Documentation

### POST /api/query
Execute natural language query

**Request:**
```json
{
  "query": "What is the average departure delay?",
  "context": null
}
```

**Response:**
```json
{
  "status": "success",
  "answer": "The average departure delay is 9.44 minutes.",
  "sql_query": "SELECT AVG(DepDelay) FROM hflights LIMIT 1000",
  "execution_time_ms": 1234
}
```

### GET /api/health
Check service health status

### GET /api/examples
Get example queries

## Configuration

### Backend Environment Variables (.env)
```bash
DATABASE_PATH=../data/flight.db
OPENAI_API_KEY=your-api-key
LLM_MODEL=gpt-4
LLM_TEMPERATURE=0.0
MAX_QUERY_RESULTS=1000
QUERY_TIMEOUT_SECONDS=30
LOG_LEVEL=INFO
CORS_ORIGINS=["http://localhost:8501"]
```

### Frontend Environment Variables (.env)
```bash
BACKEND_API_URL=http://localhost:8000
```

## Troubleshooting

### Backend won't start
- Verify Python 3.10+ is installed
- Check that all dependencies are installed
- Ensure `.env` file has OPENAI_API_KEY set
- Verify database file exists at specified path

### Frontend won't connect
- Ensure backend is running on port 8000
- Check BACKEND_API_URL in frontend/.env
- Verify CORS settings in backend config

### Query errors
- Check backend logs for SQL generation errors
- Verify database connection with health endpoint
- Try rephrasing the question
- Check OpenAI API rate limits

## License

MIT License - see LICENSE file for details

## Contributing

1. Follow the constitution principles
2. Ensure all tests pass
3. Maintain 80%+ code coverage
4. Run pre-commit hooks before committing
5. Update documentation for new features

## Support

For issues and feature requests, please use the GitHub issue tracker.
