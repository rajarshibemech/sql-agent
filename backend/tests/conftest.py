"""Pytest configuration and fixtures."""

import pytest
from unittest.mock import Mock


@pytest.fixture
def mock_llm():
    """Mock LLM for testing."""
    mock = Mock()
    mock.run.return_value = "Test response"
    return mock


@pytest.fixture
def mock_database():
    """Mock database for testing."""
    mock = Mock()
    mock.run.return_value = "1"
    mock.get_usable_table_names.return_value = ["hflights"]
    return mock


@pytest.fixture
def sample_query_request():
    """Sample query request for testing."""
    return {
        "query": "What is the average departure delay?",
        "context": None,
    }


@pytest.fixture
def sample_dataframe():
    """Sample pandas DataFrame for visualization testing."""
    import pandas as pd

    return pd.DataFrame(
        {
            "Month": [1, 2, 3, 4, 5],
            "AvgDelay": [10.5, 12.3, 8.7, 9.2, 11.1],
        }
    )
