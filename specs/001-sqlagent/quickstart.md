# Quickstart Guide: SQL Query Chatbot

**Last Updated**: 2026-02-03  
**Related**: [plan.md](./plan.md) | [data-model.md](./data-model.md)

## Prerequisites

- Python 3.10 or higher
- GCP service account JSON file (service-account-shared.json)
- Git
- Terminal/Command Line access

## Quick Setup (5 minutes)

### 1. Clone and Navigate

```bash
cd /Users/rajarshi.guha/projects/sql-agent
```

### 2. Set Up Backend

```bash
# Create backend directory structure
mkdir -p backend/src/{models,services,api,utils}
mkdir -p backend/tests/{unit,integration,security}

# Create virtual environment
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install --upgrade pip
pip install fastapi uvicorn langchain langchain-google-genai langchain-community \
    sqlalchemy google-generativeai google-auth pydantic python-dotenv pandas bokeh \
    black pylint flake8 mypy bandit
```

### 3. Configure Environment

```bash
# Create .env file in backend/
cat > .env << 'EOF'
DATABASE_PATH=../data/flight.db
GCP_SERVICE_ACCOUNT_PATH=../credentials/service-account-shared.json
LLM_MODEL=gemini-2.0-flash-exp
LLM_TEMPERATURE=0.0
MAX_QUERY_RESULTS=1000
QUERY_TIMEOUT_SECONDS=30
LOG_LEVEL=INFO
CORS_ORIGINS=["http://localhost:8501"]
EOF

# ⚠️ IMPORTANT: Ensure service-account-shared.json exists in ../credentials/
```

### 4. Set Up Frontend

```bash
# Return to project root and create frontend
cd ..
mkdir -p frontend/src/{components,services,utils}
mkdir -p frontend/tests
mkdir -p frontend/.streamlit

# Create frontend virtual environment
cd frontend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install streamlit requests bokeh pandas
```

### 5. Configure Streamlit

```bash
# Create Streamlit config
cat > .streamlit/config.toml << 'EOF'
[theme]
primaryColor = "#0066cc"
backgroundColor = "#ffffff"
secondaryBackgroundColor = "#f0f2f6"
textColor = "#262730"
font = "sans serif"

[server]
port = 8501
enableCORS = false
enableXsrfProtection = false
EOF

# Create frontend .env
cat > .env << 'EOF'
BACKEND_API_URL=http://localhost:8000
EOF
```

### 6. Verify Database

```bash
# Check that flight.db exists
cd ..
ls -lh data/flight.db

# Should show: -rw-r--r--  1 user  staff   ~50M  data/flight.db
```

## Running the Application

### Terminal 1: Start Backend

```bash
cd backend
source venv/bin/activate
uvicorn src.main:app --reload --host 0.0.0.0 --port 8000
```

Expected output:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
```

### Terminal 2: Start Frontend

```bash
cd frontend
source venv/bin/activate
streamlit run src/app.py
```

Expected output:
```
  You can now view your Streamlit app in your browser.

  Local URL: http://localhost:8501
  Network URL: http://192.168.x.x:8501
```

### Access the Application

Open your browser to: **http://localhost:8501**

## Testing the Setup

### 1. Health Check (Backend)

```bash
curl http://localhost:8000/api/health
```

Expected response:
```json
{
  "status": "healthy",
  "database": "connected",
  "llm_service": "available",
  "version": "1.0.0",
  "timestamp": "2026-02-03T10:30:00Z"
}
```

### 2. Test Query (Backend API)

```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"query": "What is the average departure delay?"}'
```

### 3. Test Frontend

1. Open http://localhost:8501
2. Type in the chat: "What is the average departure delay?"
3. Click Send or press Enter
4. Should receive a response with the calculated average

## Example Queries to Try

### Simple Queries
- "What is the average departure delay?"
- "How many flights are in the database?"
- "Which airline has the most flights?"

### Queries with Visualizations
- "Show me average delays by month"
- "Compare Southwest and United delays"
- "Show flight distribution by carrier"

### Time-Based Queries
- "What day of the week has the most delays?"
- "Show me delays in December"
- "Which month had the longest flights?"

### Route Queries
- "How many flights from Houston to Dallas?"
- "What's the busiest destination?"
- "Show me all routes from IAH"

## Project Structure

```
sql-agent/
├── data/
│   └── flight.db                 # SQLite database (existing)
│
├── backend/
│   ├── venv/                     # Python virtual environment
│   ├── src/
│   │   ├── main.py              # FastAPI app (create this)
│   │   ├── config.py            # Configuration (create this)
│   │   ├── models/              # Pydantic models
│   │   ├── services/            # Business logic
│   │   ├── api/                 # API routes
│   │   └── utils/               # Utilities
│   ├── tests/                   # Tests
│   ├── .env                     # Environment variables
│   └── requirements.txt         # Dependencies
│
└── frontend/
    ├── venv/                    # Python virtual environment
    ├── src/
    │   ├── app.py              # Streamlit app (create this)
    │   ├── components/         # UI components
    │   ├── services/           # API client
    │   └── utils/              # Utilities
    ├── .streamlit/
    │   └── config.toml         # Streamlit config
    └── .env                    # Environment variables
```

## Development Workflow

### 1. Backend Development

```bash
cd backend
source venv/bin/activate

# Run tests
pytest tests/ -v

# Run with auto-reload
uvicorn src.main:app --reload

# Check code quality
black src/ tests/
pylint src/
mypy src/
bandit -r src/
```

### 2. Frontend Development

```bash
cd frontend
source venv/bin/activate

# Run Streamlit with auto-reload (default)
streamlit run src/app.py

# Run tests
pytest tests/ -v
```

### 3. Full Stack Testing

1. Start both backend and frontend
2. Test queries through the UI
3. Check backend logs for SQL queries
4. Verify visualizations render correctly

## Troubleshooting

### Backend won't start

**Issue**: `ModuleNotFoundError: No module named 'fastapi'`
```bash
cd backend
source venv/bin/activate
pip install -r requirements.txt
```

**Issue**: `Database not found`
```bash
# Check DATABASE_PATH in backend/.env
# Should point to: ../data/flight.db
# Verify file exists:
ls -l ../data/flight.db
```

**Issue**: `OpenAI API error`
```bash
# Verify API key in backend/.env
# Test key:
python -c "import openai; openai.api_key='your-key'; print('OK')"
```

### Frontend won't start

**Issue**: `ModuleNotFoundError: No module named 'streamlit'`
```bash
cd frontend
source venv/bin/activate
pip install -r requirements.txt
```

**Issue**: `Connection refused to backend`
```bash
# 1. Verify backend is running on port 8000
curl http://localhost:8000/api/health

# 2. Check BACKEND_API_URL in frontend/.env
# Should be: http://localhost:8000
```

### Query errors

**Issue**: "Unable to process query"
- Check backend logs for SQL generation errors
- Try rephrasing the question
- Ensure database connection is healthy

**Issue**: "Rate limit exceeded"
- OpenAI API rate limits reached
- Wait a few seconds and retry
- Consider upgrading API tier

**Issue**: Visualization not showing
- Check browser console for JavaScript errors
- Verify query returns appropriate data structure
- Check backend logs for visualization type selection

## Next Steps

1. **Review**: Read [spec.md](./spec.md) for feature requirements
2. **Implement**: Follow [tasks.md](./tasks.md) for implementation checklist
3. **Test**: Run security tests for SQL/prompt injection
4. **Deploy**: Set up Docker containers for production deployment

## Useful Commands

```bash
# Backend
cd backend && source venv/bin/activate
uvicorn src.main:app --reload                    # Start dev server
pytest tests/ -v --cov=src                       # Run tests with coverage
black src/ && pylint src/ && mypy src/           # Code quality checks

# Frontend  
cd frontend && source venv/bin/activate
streamlit run src/app.py                         # Start Streamlit
pytest tests/ -v                                 # Run tests

# Database
sqlite3 data/flight.db "SELECT COUNT(*) FROM hflights;"    # Row count
sqlite3 data/flight.db ".schema hflights"                  # Table schema
sqlite3 data/flight.db ".tables"                           # List tables

# Monitoring
tail -f backend/logs/app.log                     # Watch backend logs
curl http://localhost:8000/api/health            # Health check
```

## Support

- Review [data-model.md](./data-model.md) for API contracts
- Check [research.md](./research.md) for technical decisions
- See [plan.md](./plan.md) for architecture overview
- Refer to [constitution.md](../.specify/memory/constitution.md) for coding standards

---

**Ready to Start**: You now have everything needed to run the SQL Query Chatbot locally! 🚀
