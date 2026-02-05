"""API client for backend communication."""

import os
from typing import Optional, Dict, Any
import requests
from dotenv import load_dotenv

# Load environment variables
load_dotenv()


class APIClient:
    """Client for communicating with the SQL Query Chatbot backend API."""

    def __init__(self) -> None:
        """Initialize API client with backend URL."""
        self.base_url = os.getenv("BACKEND_API_URL", "http://localhost:8000")
        self.timeout = 300  # 300 seconds (5 minutes) for long-running LLM queries

    def query(self, query_text: str, context: Optional[list] = None) -> Dict[str, Any]:
        """Send query to backend and get response.

        Args:
            query_text: Natural language query
            context: Optional previous conversation context

        Returns:
            Response dictionary from backend
        """
        try:
            response = requests.post(
                f"{self.base_url}/api/query",
                json={"query": query_text, "context": context},
                timeout=self.timeout,
            )
            response.raise_for_status()
            return response.json()

        except requests.exceptions.Timeout:
            return {
                "status": "error",
                "error": {
                    "code": "TIMEOUT",
                    "message": "Query took too long to process. Please try a simpler question.",
                },
            }

        except requests.exceptions.ConnectionError:
            return {
                "status": "error",
                "error": {
                    "code": "CONNECTION_ERROR",
                    "message": "Cannot connect to backend service. Please ensure the backend is running.",
                },
            }

        except requests.exceptions.RequestException as e:
            return {
                "status": "error",
                "error": {
                    "code": "REQUEST_ERROR",
                    "message": f"Failed to communicate with backend: {str(e)}",
                },
            }

    def health_check(self) -> Dict[str, Any]:
        """Check backend health status.

        Returns:
            Health status dictionary
        """
        try:
            response = requests.get(
                f"{self.base_url}/api/health", timeout=5
            )
            response.raise_for_status()
            return response.json()

        except Exception:
            return {"status": "unhealthy"}

    def get_examples(self) -> Dict[str, Any]:
        """Get example queries from backend.

        Returns:
            Examples dictionary with categorized queries
        """
        try:
            response = requests.get(
                f"{self.base_url}/api/examples", timeout=5
            )
            response.raise_for_status()
            return response.json()

        except Exception:
            # Return default examples on failure
            return {"examples": []}
