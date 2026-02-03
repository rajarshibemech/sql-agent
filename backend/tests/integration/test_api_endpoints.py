"""Integration tests for API endpoints."""

import pytest
from fastapi.testclient import TestClient
from src.main import app

client = TestClient(app)


class TestHealthEndpoint:
    """Tests for /api/health endpoint."""

    def test_health_check_returns_200(self):
        """Test that health endpoint returns 200 OK."""
        response = client.get("/api/health")
        assert response.status_code == 200

    def test_health_check_has_required_fields(self):
        """Test that health response has all required fields."""
        response = client.get("/api/health")
        data = response.json()
        assert "status" in data
        assert "database" in data
        assert "llm_service" in data
        assert "version" in data


class TestExamplesEndpoint:
    """Tests for /api/examples endpoint."""

    def test_examples_returns_200(self):
        """Test that examples endpoint returns 200 OK."""
        response = client.get("/api/examples")
        assert response.status_code == 200

    def test_examples_has_categories(self):
        """Test that examples response has categories."""
        response = client.get("/api/examples")
        data = response.json()
        assert "examples" in data
        assert len(data["examples"]) > 0


class TestQueryEndpoint:
    """Tests for /api/query endpoint."""

    def test_query_requires_query_text(self):
        """Test that query endpoint requires query text."""
        response = client.post("/api/query", json={})
        assert response.status_code == 422  # Validation error

    def test_query_rejects_empty_string(self):
        """Test that empty query string is rejected."""
        response = client.post("/api/query", json={"query": ""})
        assert response.status_code == 422

    def test_query_rejects_too_long_string(self):
        """Test that overly long queries are rejected."""
        long_query = "x" * 501
        response = client.post("/api/query", json={"query": long_query})
        assert response.status_code == 422
