"""Unit tests for visualization service."""

import pytest
import pandas as pd
from src.services.visualization import VisualizationService


class TestVisualizationService:
    """Tests for automatic visualization type selection."""

    def test_empty_dataframe_returns_none(self):
        """Test that empty DataFrame returns no visualization."""
        df = pd.DataFrame()
        viz = VisualizationService.create_visualization(df, "test query")
        assert viz.type == "none"

    def test_single_value_returns_none(self):
        """Test that single value returns no visualization."""
        df = pd.DataFrame({"value": [42]})
        viz = VisualizationService.create_visualization(df, "test query")
        assert viz.type == "none"

    def test_categorical_numeric_returns_bar(self):
        """Test that categorical + numeric data returns bar chart."""
        df = pd.DataFrame(
            {
                "Carrier": ["AA", "UA", "WN"],
                "AvgDelay": [10.5, 12.3, 8.7],
            }
        )
        viz = VisualizationService.create_visualization(df, "average delay by carrier")
        assert viz.type == "bar"
        assert viz.data is not None
        assert "x" in viz.data
        assert "y" in viz.data

    def test_percentage_query_returns_pie(self):
        """Test that percentage/proportion queries return pie chart."""
        df = pd.DataFrame(
            {
                "Carrier": ["AA", "UA", "WN"],
                "FlightCount": [100, 150, 200],
            }
        )
        viz = VisualizationService.create_visualization(
            df, "show percentage distribution by carrier"
        )
        assert viz.type == "pie"
        assert viz.data is not None

    def test_large_dataset_returns_table(self):
        """Test that large datasets return table visualization."""
        df = pd.DataFrame(
            {
                "Col1": range(100),
                "Col2": range(100, 200),
                "Col3": range(200, 300),
            }
        )
        viz = VisualizationService.create_visualization(df, "show all data")
        assert viz.type == "table"
