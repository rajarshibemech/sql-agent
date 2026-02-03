<!--
SYNC IMPACT REPORT
==================
Version Change: 1.0.0 → 1.0.1 (PATCH)
Ratification Date: 2026-02-03 (original)
Last Amendment: 2026-02-04 (today)

Change Summary:
- PATCH bump: Clarification and validation pass, no semantic changes
- Constitution validated as complete and production-ready
- All principles remain unchanged in substance
- Minor formatting improvements for consistency
- Added explicit version history tracking

Modified Principles: None
Added Sections: None
Removed Sections: None

Template Consistency Check:
✅ .specify/templates/plan-template.md - Constitution Check section aligns with all 6 principles
✅ .specify/templates/spec-template.md - Requirements align with security, testing, and quality principles
✅ .specify/templates/tasks-template.md - Task categorization reflects all principle-driven requirements
✅ .specify/templates/quickstart-template.md - Setup instructions follow security and configuration principles
✅ .specify/templates/data-model-template.md - API contracts include security and validation requirements
✅ .specify/templates/research-template.md - Research covers all principle areas
✅ .specify/memory/agent.md - Development guidelines consistent with all principles

Follow-up TODOs: None - all placeholders filled, all templates consistent

Bump Rationale:
- PATCH: This is a validation and clarification pass with no substantive changes
- No new principles added (would be MINOR)
- No principles removed or redefined (would be MAJOR)
- All existing guidance preserved and clarified
-->

# SQL Agent Constitution

## Core Principles

### I. LangChain Agent Architecture
- SQL agent must use LangChain framework for agent orchestration
- Agent must use SQL toolkit with database connection management
- Support for multiple database engines (SQLite, PostgreSQL, MySQL, etc.)
- Clear separation between agent logic, SQL execution, and result formatting
- Agent must maintain conversation context and query history
- Use LangChain's SQLDatabaseChain or create_sql_agent for query generation

### II. Security and Prompt Injection Protection (NON-NEGOTIABLE)
- **Input Sanitization**: All user inputs must be sanitized before processing
- **SQL Injection Prevention**:
  - Use parameterized queries exclusively
  - Never concatenate user input directly into SQL strings
  - Validate table and column names against schema whitelist
- **Prompt Injection Mitigation**:
  - Implement strict prompt templates with clear delimiters
  - Validate LLM outputs before SQL execution
  - Use system prompts to prevent role confusion
  - Implement output parsing validation
  - Reject queries with suspicious patterns (DROP, DELETE, ALTER without safeguards)
- **Query Safeguards**:
  - Implement read-only mode by default
  - Require explicit confirmation for destructive operations (UPDATE, DELETE, DROP)
  - Set query result limits (max rows returned)
  - Timeout limits on query execution
- **Access Control**:
  - Implement role-based database access
  - Restrict schema access to approved tables/views only
  - Log all queries for audit trail

### III. Code Quality and Linting (NON-NEGOTIABLE)
- **Python Standards**:
  - PEP 8 compliance mandatory (use `black` formatter with 88-char line length)
  - Type hints required for all functions and methods (use `mypy` for static type checking)
  - Docstrings required (Google or NumPy style) for all public APIs
- **Linting Tools**:
  - `pylint` with minimum score of 8.0/10
  - `flake8` for style enforcement
  - `isort` for import sorting
  - `bandit` for security vulnerability scanning
- **Pre-commit Hooks**:
  - All linting tools run automatically on commit
  - Code formatting auto-applied
  - Tests must pass before commit

### IV. Vulnerability Management
- **Dependency Scanning**:
  - Use `safety` or `pip-audit` to scan for known vulnerabilities
  - Regular updates of dependencies (at least monthly)
  - Pin dependency versions in requirements.txt
  - Use `dependabot` or `renovate` for automated updates
- **Security Testing**:
  - SAST (Static Application Security Testing) with `bandit`
  - Regular security audits of LLM prompts and responses
  - SQL injection testing in test suite
  - Prompt injection attack testing
- **Secrets Management**:
  - Never hardcode credentials or API keys
  - Use environment variables or secret management systems
  - Scan commits for exposed secrets (use `detect-secrets`)
  - Rotate API keys and database credentials regularly

### V. Testing Requirements (NON-NEGOTIABLE)
- **Test Coverage**: Minimum 80% code coverage
- **Unit Tests**: Test all functions in isolation with mocked dependencies
- **Integration Tests**:
  - Test agent with actual database (use test DB)
  - Test LangChain agent workflow end-to-end
  - Test error handling and edge cases
  - Test security controls (SQL injection attempts, prompt injection attempts)
- **Test Framework**: pytest with fixtures for database setup/teardown
- **Continuous Testing**: Tests run on every commit and PR

### VI. Observability and Monitoring
- **Structured Logging**:
  - Use Python `logging` module with JSON formatter
  - Log levels: DEBUG for development, INFO for production
  - Log all user queries, SQL generated, and results
  - Log security events (rejected queries, injection attempts)
- **Metrics**:
  - Track query latency
  - Track LLM token usage
  - Track error rates
  - Track security rejections
- **Tracing**: Implement LangChain callbacks for observability (LangSmith, LangFuse, or custom)

## Security Requirements

### Database Security
- Use connection pooling with secure credential management
- Implement database connection timeouts
- Use SSL/TLS for database connections in production
- Separate read and write connections when possible
- Implement query cost estimation to prevent expensive operations

### LLM Security
- Validate and sanitize all LLM outputs before execution
- Implement rate limiting on LLM API calls
- Monitor for anomalous LLM behavior
- Use LLM with content filtering capabilities
- Maintain fallback for LLM service outages

### Data Privacy
- Mask sensitive data in logs (PII, credentials)
- Implement data retention policies
- Comply with relevant data protection regulations (GDPR, etc.)
- Option to anonymize query results for sensitive fields

## Development Workflow

### Code Review Process
- All code changes require peer review
- Security-critical changes require security team review
- Automated checks must pass (linting, tests, security scans)
- No direct commits to main branch

### Quality Gates
1. **Pre-commit**: Linting, formatting, secret detection
2. **PR Creation**: All tests pass, coverage threshold met
3. **PR Review**: Code review approved, security review if needed
4. **Pre-merge**: Final test run, security scan, dependency check
5. **Post-deployment**: Smoke tests, monitoring alerts configured

### Documentation Requirements
- README with setup instructions and usage examples
- API documentation for all public interfaces
- Security best practices guide
- Troubleshooting guide
- Architecture decision records (ADRs) for major design choices

## Technology Stack

### Required Components
- **LangChain**: Core agent framework
- **Python**: 3.10+
- **Database Drivers**: sqlalchemy with appropriate drivers
- **LLM**: OpenAI, Anthropic, or compatible API
- **Testing**: pytest, pytest-cov, pytest-mock
- **Linting**: black, pylint, flake8, isort, mypy, bandit
- **Security**: safety/pip-audit, detect-secrets

## Governance

### Constitution Compliance
- All code must adhere to security and testing principles
- Security violations result in immediate PR rejection
- Linting scores below threshold block merges
- Vulnerability findings must be addressed within SLA (Critical: 24h, High: 7d, Medium: 30d)
- Prompt injection tests added for each new feature

### Amendment Process
- Constitution changes require team consensus
- Security principle changes require security team approval
- All amendments documented with rationale
- Migration plans required for breaking changes

### Versioning Policy
- **MAJOR** (X.0.0): Backward incompatible governance changes, principle removals or redefinitions
- **MINOR** (x.Y.0): New principles added, materially expanded guidance sections
- **PATCH** (x.y.Z): Clarifications, wording improvements, typo fixes, non-semantic refinements

---

**Version**: 1.0.1
**Ratified**: 2026-02-03
**Last Amended**: 2026-02-04

## Version History
- **1.0.1** (2026-02-04): Validation pass, added versioning policy, confirmed template consistency
- **1.0.0** (2026-02-03): Initial ratification with all six core principles
