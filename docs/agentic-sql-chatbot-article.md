# Building an Agentic SQL Copilot for Flight Analytics

![System Overview](../images/img1.png)

Modern data teams want conversational tooling that stays safe, explainable, and deployable in enterprise environments. This guide describes how the SQL Query Chatbot project combines LangChain, Google Gemini, FastAPI, and Streamlit to turn plain-language flight questions into trustworthy SQL insights. Use it as a blueprint for your own agentic database assistant or as the backbone for a Medium article.

## Overview

- **Purpose**: natural-language SQL assistant focused on the 2011 hflights dataset, delivering answers plus visualizations.
- **Core stack**: LangChain SQL agent (Gemini/Vertex AI), FastAPI backend, Streamlit frontend, SQLite data store.
- **Guardrails**: SQL validation, prompt-injection filters, small-talk detection, structured logging.
- **Extras**: automatic visualization detection, example-driven onboarding, detailed health checks.
- **Artifacts**: Markdown walkthrough, Mermaid diagrams, rich README, and publish-ready documentation inside `docs/`.
- **Spec-driven**: Built via Speckit (SpecKit) artifacts—plan, tasks, checklists, and constitution—to keep implementation aligned with the product spec.

## 1. Framing the Problem

Analysts struggle to extract insight from relational data when they lack SQL expertise. Traditional dashboards cannot keep up with ad-hoc questions, yet giving blanket database access introduces both security and compliance risk. The goal is to:

- translate natural-language questions about the hflights dataset into safe SQL statements
- guard against prompt and SQL injection attempts before running any query
- return conversational answers with supporting charts
- offer the same experience through an API and a chat-style UI

## 2. Architecture Tour

![Layered Architecture](../images/img2.png)

The repository splits into three layers:

1. **Backend (FastAPI)** — provides REST endpoints that orchestrate LangChain, Gemini, and validation services. All sensitive logic lives here.
2. **Frontend (Streamlit)** — renders the conversational UI, passes messages to the backend, and displays the SQL plus charts that come back.
3. **Shared Assets** — configuration, logs, and data fixtures. The SQLite copy of hflights ships in `data/flight.db` for reproducible runs.

The contract is simple: the frontend submits a question, the backend decides whether it is small talk or analytics, the LangChain agent generates SQL, and the visualization module decides if the result set deserves a chart.

## 3. Dataset Foundation

The chatbot analyzes the 2011 **hflights** dataset, a comprehensive snapshot of departures from Houston airports. The raw export from Kaggle lives at [data/hflights.csv](data/hflights.csv) with 227,497 rows. Each record encodes:

- Calendar context (`Year`, `Month`, `DayofMonth`, `DayOfWeek`, `DepTime`, `ArrTime`) for temporal slicing.
- Operator identifiers (`UniqueCarrier`, `FlightNum`, `TailNum`) tying movements to airlines and tail numbers.
- Performance metrics (`ArrDelay`, `DepDelay`, `ActualElapsedTime`, `AirTime`, `TaxiIn`, `TaxiOut`, `Distance`) used for punctuality and efficiency analysis.
- Reliability flags (`Cancelled`, `CancellationCode`, `Diverted`) that surface disruptions and the reason codes behind them.

Field descriptions are mirrored in [data/flight_metadata.csv](data/flight_metadata.csv) to support feature engineering and onboarding. A SQLite mirror of the same data ships as [data/flight.db](data/flight.db) so the backend can execute SQL locally without additional imports.

```mermaid
flowchart LR
	subgraph Frontend [Streamlit Frontend]
		UI[Chat UI]
		History[Session History]
		Charts[Chart Renderer]
		UI -->|User question| APIClient
		History --> UI
		Charts --> UI
	end

	subgraph Backend [FastAPI Backend]
		Router[/API Router/]
		Guardrails[Small-talk & Security Filters]
		Agent[LangChain Gemini SQL Agent]
		Validator[SQL & Prompt Validation]
		DB[(SQLite hflights)]
		VizService[Visualization Service]
		Router --> Guardrails
		Guardrails --> Agent
		Agent --> Validator
		Validator --> DB
		DB --> Agent
		Agent --> VizService
		VizService --> Router
	end

	APIClient -.-> Router
	Router -.-> APIClient
	Charts -.-> VizService
```

## 3. Configuration and Secrets Management

![Configuration Flow](../images/img3.png)

All environment variables flow through `backend/src/config.py`, which uses Pydantic Settings. A few highlights:

- **Database Path** defaults to `../data/flight.db`, but you can redirect to any SQLite file.
- **Gemini Authentication** reads either a `GOOGLE_API_KEY` or a service-account JSON (ideal for VPC Service Controls). The helper fetches and refreshes OAuth tokens automatically.
- **Vertex AI Endpoint Overrides** let you point at the `aiplatform-genai1` endpoint for perimeter-compliant deployments.
- **Rate and Result Limits** (`QUERY_TIMEOUT_SECONDS`, `MAX_QUERY_RESULTS`) keep runaway queries under control.

This pattern avoids sprinkling secret logic throughout the codebase and makes it trivial to rotate credentials.

## 4. Backend Codebase Walkthrough

**Entrypoint and server wiring** live in [backend/src/main.py](backend/src/main.py). The module instantiates the FastAPI app, enables CORS, registers the API router, and performs startup health checks (database connectivity, model selection) with structured logging.

**Configuration management** is centralized in [backend/src/config.py](backend/src/config.py). It loads environment variables via Pydantic Settings, issues Google service-account tokens, exposes Vertex AI endpoint overrides, and keeps runtime values (temperature, timeouts, result caps) consistent across services.

**Routing layer** sits in [backend/src/api/routes.py](backend/src/api/routes.py). Endpoints `/api/query`, `/api/health`, `/api/examples`, and `/api/schema` sanitize inputs, prevent prompt injection, call the SQL agent, and build typed responses defined under [backend/src/models](backend/src/models).

**Service abstractions** include [backend/src/services/database.py](backend/src/services/database.py) for SQLite access, [backend/src/services/sql_agent.py](backend/src/services/sql_agent.py) for LangChain orchestration and visualization handoff, and [backend/src/services/visualization.py](backend/src/services/visualization.py) for chart recommendations.

### Deep Dive: LangChain SQL Agent

- **LLM bootstrap** — `SQLAgentService` inspects configuration and either instantiates `ChatGoogleGenerativeAI` (direct Gemini API key) or `ChatVertexAI` (service-account credentials, VPC-SC endpoint overrides). Temperature and model names come from `settings` so operators can swap deployments without touching code.
- **Prompting strategy** — A strict `SQL_PREFIX` forces the agent to enumerate tools (`sql_db_list_tables`, `sql_db_schema`, `sql_db_query`, `sql_db_query_checker`), produce SELECT-only statements with LIMIT clauses, and emit thought/action traces in ReAct format. This prompt is injected via the `prefix` argument to `create_sql_agent`.
- **Executor wiring** — `create_sql_agent` binds the LLM to LangChain’s SQL toolkit using the `zero-shot-react-description` agent type. We cap iterations at 15, enable verbose logging, and set `handle_parsing_errors=True` so malformed outputs trigger retries.
- **Tool interception** — The service wraps `self.db.run` temporarily to capture each SQL statement issued by the agent. This enables validation before returning results to the user.
- **Validation + execution** — Extracted SQL goes through `validate_sql` (rejecting non-SELECTs, missing LIMIT, dangerous keywords). Only approved statements execute via SQLite; raw tuples are promoted to pandas DataFrames for visualization.
- **Small-talk guardrail** — `_is_small_talk` uses regex checks to short-circuit chit-chat and return canned answers, keeping LLM tokens focused on analytics.
- **Visualization handshake** — If a DataFrame emerges, the service hands it to `VisualizationService.get_visualization_type_and_data`, producing chart configs that flow back to the frontend.

```python
class SQLAgentService:
	def __init__(self):
		self.db = DatabaseService().get_db()  # LangChain SQLDatabase wrapper around flight.db

		if settings.GOOGLE_API_KEY:
			self.llm = ChatGoogleGenerativeAI(...)
		else:
			token = settings.get_access_token()  # Validates service-account credentials
			credentials = settings.get_credentials()
			model_name = settings.LLM_MODEL
			if "gemini-2.0-flash" in model_name:
				model_name = "gemini-2.5-flash"  # Normalize deprecated alias
			self.llm = ChatVertexAI(..., model=model_name, credentials=credentials,...)

		self.agent = create_sql_agent(
			llm=self.llm,
			db=self.db,
			agent_type="zero-shot-react-description",
			verbose=True,
			max_iterations=15,
			early_stopping_method="force",
			prefix=SQL_PREFIX.format(max_results=settings.MAX_QUERY_RESULTS),
			handle_parsing_errors=True,
			suffix="""Begin!\n\nQuestion: {input}\nThought: ...\n{agent_scratchpad}""",
		)

		self.agent_executor = self.agent
		self.last_steps = []
		self.last_sql_query = None

	def query(self, question: str) -> Dict[str, Any]:
		if self._is_small_talk(question):
			return self._handle_small_talk(question)

		for attempt in range(max_retries):
			self.last_sql_query = None
			self.last_steps = []

			original_db_run = self.db.run

			def wrapped_db_run(query, *args, **kwargs):
				if "SELECT" in query.upper():
					self.last_sql_query = query  # capture tool output
				return original_db_run(query, *args, **kwargs)

			self.db.run = wrapped_db_run

			try:
				try:
					agent_output = self.agent_executor.invoke({"input": question})
					result = agent_output.get("output", str(agent_output))
				except Exception:
					result = self.agent_executor.run(question)
			finally:
				self.db.run = original_db_run

			sql_query = self._extract_sql_from_steps()

			if sql_query:
				is_valid, error = validate_sql(sql_query)
				if not is_valid:
					return {"answer": f"Invalid SQL generated: {error}", "result_data": None}

				try:
					conn = sqlite3.connect(settings.DATABASE_PATH)
					cursor = conn.cursor()
					cursor.execute(sql_query)
					raw_results = cursor.fetchall()
					column_names = [d[0] for d in cursor.description] if cursor.description else []
					conn.close()
				except Exception:
					raw_results = self.db.run(sql_query)

				if raw_results and column_names:
					df_for_viz = pd.DataFrame(raw_results, columns=column_names)
					result_data = df_for_viz
				else:
					result_data = str(raw_results)

			response = {"answer": result, "result_data": ...}

			if sql_query:
				response["sql_query"] = sql_query

			if isinstance(result_data, pd.DataFrame):
				viz_analysis = VisualizationService.get_visualization_type_and_data(result_data, question)
				if viz_analysis.get("should_plot"):
					response.update({
						"visualization_type": viz_analysis["viz_type"],
						"visualization_data": viz_analysis["plot_data"],
						"visualization_config": viz_analysis["config"],
					})

			return response
```

The snippet above highlights how the class wires LangChain primitives, intercepts SQL, executes queries, and augments responses with charts.

**Utility helpers** in [backend/src/utils/security.py](backend/src/utils/security.py) and [backend/src/utils/logger.py](backend/src/utils/logger.py) enforce SQL validation, prompt hardening, and consistent logging formats.

**Quality gates** reside under [backend/tests](backend/tests) with unit, integration, and security suites plus fixtures to simulate agent behavior.

## 5. Frontend Codebase Walkthrough

**Streamlit shell** is implemented in [frontend/src/app.py](frontend/src/app.py). It manages session history, launches health checks, renders chat turns, and surfaces SQL plus chart toggles.

**Backend communication** is handled by [frontend/src/services/api_client.py](frontend/src/services/api_client.py). The client honors `BACKEND_API_URL`, retries gracefully, and exposes helpers for queries, health checks, and example retrieval.

**Visualization rendering** lives in [frontend/src/components/visualization.py](frontend/src/components/visualization.py), where Vega-lite compatible payloads from the server become Streamlit charts.

**Shared utilities** under [frontend/src/utils](frontend/src/utils) keep formatting helpers and theme tweaks isolated, while `.streamlit/config.toml` locks in layout defaults.

## 6. Backend Request Lifecycle

![Backend Flow](../images/img4.png)

The FastAPI application sets the stage. On startup, it:

1. Loads settings, configures CORS, and registers routers.
2. Verifies database connectivity through `DatabaseService`.
3. Logs runtime context (model name, database path) for observability.

At runtime, `/api/query` executes the following steps:

- **Conversation Guardrails** — `SQLAgentService` detects greetings and small talk with regex heuristics and replies with onboarding hints instead of wasting tokens.
- **Agent Initialization** — Constructs a LangChain SQL agent with a Gemini chat model (either `langchain-google-genai` using the API key or `ChatVertexAI` with service-account credentials). It injects a domain-specific prompt requiring SELECT-only queries, a LIMIT clause, and a structured “Thought → Action → Observation” loop.
- **Query Execution** — Captures SQL emitted during tool calls, validates it with `validate_sql`, and executes against SQLite. The wrapper ensures that only validated statements hit the database.
- **Visualization Analysis** — If the result is tabular, `VisualizationService` inspects column semantics and returns chart metadata alongside the natural-language answer.

```mermaid
sequenceDiagram
	participant Client as Streamlit Client
	participant API as FastAPI /api/query
	participant Guard as Guardrails
	participant Agent as LangChain Gemini Agent
	participant Val as SQL Validator
	participant DB as SQLite
	participant Viz as Visualization Service

	Client->>API: POST question
	API->>Guard: preprocess message
	alt small talk
		Guard-->>API: onboarding reply
		API-->>Client: friendly response
	else analytics question
		Guard-->>Agent: sanitized prompt
		Agent->>Val: generated SQL
		Val->>DB: execute safe SQL
		DB-->>Agent: rows + metadata
		Agent-->>Viz: result set
		Viz-->>API: visualization payload
		API-->>Client: answer + SQL + chart config
	end
```

## 7. Security and Compliance Layers

![Security Controls](../images/img5.png)

Security cannot be an afterthought for autonomous SQL agents. The project implements defense in depth:

- **SQL Validation** rejects statements missing LIMIT clauses, containing keywords like DELETE/UPDATE, or referencing unknown tables.
- **Prompt Injection Filters** scan user input for malicious phrases that try to override system instructions.
- **Structured Logging** records every query attempt, validation message, and visualization decision under `logs/` for audit trails.
- **Small Talk Handling** keeps the agent from fabricating SQL for casual chats.
- **Safeguards to enforce**:
	- Restrict database credentials to read-only accounts and rotate them regularly.
	- Cap result sets (`MAX_QUERY_RESULTS`) and execution duration (`QUERY_TIMEOUT_SECONDS`) to prevent resource exhaustion.
	- Sanitize user input before it reaches LangChain tools (escape quotes, strip control characters, normalize whitespace).
	- Reject cross-database references or attempts to access system tables outside the `hflights` schema.
	- Monitor token usage and throttle repeated failing requests to mitigate abuse.
	- Surface guardrail breaches (prompt injection, invalid SQL) with clear, non-technical error messages to guide users.
	- Log anonymized request metadata for incident response while complying with privacy obligations.

Together, these measures let the chatbot operate safely even when exposed to untrusted users.

## 8. Visualization Intelligence

![Visualization Types](../images/img6.png)

End users expect more than raw numbers. `VisualizationService` turns SQL results into ready-to-plot payloads by:

1. Detecting when result sets contain numeric metrics grouped by categories or time.
2. Selecting a chart type (bar, line, scatter) that fits the data semantics.
3. Packaging Vega-lite-style configuration plus the filtered data for Streamlit.

If the agent returns a single scalar or sparse table, the service gracefully skips chart generation.

## 9. Streamlit Frontend Experience

The Streamlit application (in `frontend/src/app.py`) manages chat history, session state, and layout. For each request it:

- Displays previous turns with Markdown formatting.
- Hits the backend API and extracts the answer, SQL statement, and visualization config.
- Renders charts using the returned metadata, keeping the rendering logic thin.
- Surfaces validation errors or off-topic responses to educate the user.

Because all business logic lives in the backend, the UI remains a lightweight client that you can embed into other portals.

## 10. Testing, Tooling, and Operational Tips

Quality gates are non-negotiable:

- **Testing Suite** — Unit, integration, and security cases live under `backend/tests`. Run `pytest -v --cov=src` to confirm the 80% coverage target.
- **Static Analysis** — `black`, `pylint`, `flake8`, `mypy`, and `bandit` ensure style, typing, and vulnerability hygiene. Pre-commit hooks wire them together.
- **Monitoring** — Tail `logs/backend.log` during local development; in production, ship the same events to your centralized logging stack.

## 11. Deployment Considerations

When promoting to staging or production:

- Rotate `GOOGLE_API_KEY` or the service-account credential regularly.
- Reuse the environment-driven configuration to point at managed databases rather than the sample SQLite file.
- Lock down outbound network access so only Gemini and your database endpoints are reachable.
- Instrument additional metrics (latency, token usage) to watch LLM performance.

## 12. Where to Go Next

- Swap the temporary `InMemoryVectorStore` used in notebooks for a persistent vector database.
- Extend `VisualizationService` with anomaly detection or predictive insights.
- Add role-based access control around `/api/query` if you expose the service outside your team.

## 13. Reproducing the Build with Speckit

1. **Study the spec pack** — Review [specs/001-sqlagent/spec.md](specs/001-sqlagent/spec.md), [specs/001-sqlagent/plan.md](specs/001-sqlagent/plan.md), [specs/001-sqlagent/tasks.md](specs/001-sqlagent/tasks.md), and [specs/001-sqlagent/data-model.md](specs/001-sqlagent/data-model.md) to understand scope, milestones, and entity contracts.
2. **Bootstrap Speckit context** — From the repository root, run `speckit plan setup specs/001-sqlagent` to load the plan, tasks, and constitution into Speckit’s context memory.
3. **Generate agent scaffolding** — Execute `speckit agent create specs/001-sqlagent/agent-file-template.md` to produce an initial development assistant profile tailored to this feature.
4. **Create implementation plan** — Use `speckit plan create specs/001-sqlagent/plan-template.md` to expand the work breakdown (backend API, LangChain service, Streamlit UI, tests).
5. **Spin up checklists** — For each phase (e.g., backend, frontend), run `speckit checklist create specs/001-sqlagent/checklists/<name>.md` to track guardrails, testing, and documentation tasks.
6. **Follow quickstart** — Consult [specs/001-sqlagent/quickstart.md](specs/001-sqlagent/quickstart.md) for environment setup, data loading, and Speckit command shortcuts.
7. **Iterate with tasks** — As you implement, mark progress via `speckit tasks update specs/001-sqlagent/tasks.md` to keep the project log synchronized.
8. **Document insights** — Capture research findings or architecture changes in [specs/001-sqlagent/research.md](specs/001-sqlagent/research.md) and archive any superseded decisions under `archive/`.
9. **Validate against constitution** — Before completion, run through the checklists and constitution requirements to ensure security, testing, and quality gates match the original spec.
10. **Publish** — Once Speckit shows all tasks complete, regenerate the README and article sections to reflect final implementation details, then share or deploy the project.

### Speckit in Practice

- **What is Speckit?** An internal specification-driven development assistant that ingests feature specs, plans, and checklists, then scaffolds tasks, agents, and documentation so teams execute exactly what product requirements demand.
- **Why use it here?** The SQL agent project leans on `specs/001-sqlagent`, giving us a single source of truth for user stories, data models, guardrails, and success metrics. Speckit converted those artifacts into actionable commands (`speckit plan setup`, `speckit tasks update`, etc.).
- **Human touch still required:**
	- Crafting nuanced prompts like `SQL_PREFIX` inside `SQLAgentService` so the LLM obeys domain-specific guardrails.
	- Implementing bespoke regex-based small-talk detection and security validation not covered by auto-scaffolding.
	- Designing dynamic visualization heuristics in `VisualizationService` where domain expertise dictates chart choices.
	- Writing this narrative article, diagrams, and README updates to communicate architecture beyond raw specs.

Speckit accelerates the structured parts of delivery—files, boilerplate, task tracking—while developers iterate on domain logic, cross-cutting concerns, and documentation that require judgment.

---

This structure keeps agents reliable, auditable, and user-friendly. Adapt the sections to your own dataset, sprinkle in developer anecdotes, and you have a publish-ready Medium article that showcases both engineering depth and practical AI governance.
