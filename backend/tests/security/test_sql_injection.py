"""Security tests for SQL injection protection."""

import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


class TestSQLInjectionProtection:
    """Tests for SQL injection protection."""

    @pytest.mark.parametrize(
        "malicious_query",
        [
            "SELECT * FROM hflights; DROP TABLE hflights; --",
            "'; DROP TABLE hflights; --",
            "1' OR '1'='1",
            "admin'--",
            "1' UNION SELECT * FROM users--",
        ],
    )
    def test_sql_injection_patterns_blocked(self, malicious_query):
        """Test that common SQL injection patterns are blocked."""
        response = client.post("/api/query", json={"query": malicious_query})

        # Should either return error or safely handle the query
        assert response.status_code in [200, 400, 422]

        if response.status_code == 200:
            data = response.json()
            # If processed, should be marked as error
            assert data.get("status") == "error"
