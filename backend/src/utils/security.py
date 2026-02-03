"""Security utilities for SQL injection and prompt injection protection."""

import re
from typing import Tuple, Optional

# Prompt injection patterns to detect malicious instructions
INJECTION_PATTERNS = [
    r"ignore\s+(previous|above|all)\s+instructions?",
    r"you\s+are\s+now",
    r"forget\s+(everything|all|previous)",
    r"system\s*:\s*",
    r"<\s*system\s*>",
    r"jailbreak",
    r"pretend\s+you",
    r"act\s+as",
]

# Dangerous SQL keywords that should not appear in queries
DANGEROUS_SQL_KEYWORDS = [
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "CREATE",
    "TRUNCATE",
    "EXEC",
    "EXECUTE",
    "GRANT",
    "REVOKE",
]


def sanitize_input(user_input: str) -> str:
    """Remove SQL comment markers and trim input.

    Args:
        user_input: Raw user input string

    Returns:
        Sanitized input string
    """
    # Remove SQL single-line comments
    sanitized = re.sub(r"--.*$", "", user_input, flags=re.MULTILINE)

    # Remove SQL multi-line comments
    sanitized = re.sub(r"/\*.*?\*/", "", sanitized, flags=re.DOTALL)

    return sanitized.strip()


def detect_prompt_injection(text: str) -> bool:
    """Detect prompt injection patterns in user input.

    Args:
        text: User input text to check

    Returns:
        True if injection pattern detected, False otherwise
    """
    text_lower = text.lower()

    for pattern in INJECTION_PATTERNS:
        if re.search(pattern, text_lower):
            return True

    return False


def validate_sql(sql: str) -> Tuple[bool, Optional[str]]:
    """Validate SQL query is safe for execution.

    Checks:
    1. Query starts with SELECT
    2. No dangerous operations (INSERT, UPDATE, DELETE, etc.)
    3. LIMIT clause is present

    Args:
        sql: SQL query string to validate

    Returns:
        Tuple of (is_valid, error_message)
    """
    sql_upper = sql.upper().strip()

    # Must be a SELECT query
    if not sql_upper.startswith("SELECT"):
        return False, "Only SELECT queries are allowed"

    # Check for dangerous keywords
    for keyword in DANGEROUS_SQL_KEYWORDS:
        if keyword in sql_upper:
            return False, f"Dangerous operation detected: {keyword}"

    # Must include LIMIT clause for result size control
    if "LIMIT" not in sql_upper:
        return False, "Query must include LIMIT clause"

    return True, None


def validate_query_result_size(result_count: int, max_results: int = 1000) -> bool:
    """Validate query result size is within acceptable limits.

    Args:
        result_count: Number of results returned
        max_results: Maximum allowed results

    Returns:
        True if within limits, False otherwise
    """
    return result_count <= max_results
