"""Visualization service for automatic chart type selection."""

import pandas as pd
from src.models.query import VisualizationData
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class VisualizationService:
    """Service for determining and creating appropriate visualizations from query results."""

    @staticmethod
    def create_visualization(df: pd.DataFrame, query: str) -> VisualizationData:
        """Determine and create visualization from query results.

        Args:
            df: Query results as pandas DataFrame
            query: Original user query text

        Returns:
            VisualizationData with chart type, data, and configuration
        """
        logger.debug(f"Creating visualization for {len(df)} rows, {len(df.columns)} columns")

        # Empty data - no visualization
        if df.empty or len(df) == 0:
            return VisualizationData(type="none")

        # Single value - no chart needed
        if len(df) == 1 and len(df.columns) == 1:
            return VisualizationData(type="none")

        # Analyze data structure
        numeric_cols = df.select_dtypes(include=["number"]).columns.tolist()
        categorical_cols = df.select_dtypes(include=["object"]).columns.tolist()
        datetime_cols = df.select_dtypes(include=["datetime64"]).columns.tolist()

        logger.debug(
            f"Column types - numeric: {numeric_cols}, categorical: {categorical_cols}, datetime: {datetime_cols}"
        )

        # Time series data - line chart
        if datetime_cols and numeric_cols:
            return VisualizationData(
                type="line",
                data={
                    "x": df[datetime_cols[0]].astype(str).tolist(),
                    "y": df[numeric_cols[0]].tolist(),
                    "labels": [datetime_cols[0], numeric_cols[0]],
                },
                config={
                    "title": f"{numeric_cols[0]} over time",
                    "x_label": datetime_cols[0],
                    "y_label": numeric_cols[0],
                },
            )

        # Categorical + Numeric data
        if categorical_cols and numeric_cols:
            query_lower = query.lower()

            # Pie chart for percentage/proportion/distribution queries
            if any(
                word in query_lower
                for word in ["percentage", "proportion", "distribution", "share"]
            ):
                return VisualizationData(
                    type="pie",
                    data={
                        "labels": df[categorical_cols[0]].tolist(),
                        "values": df[numeric_cols[0]].tolist(),
                    },
                    config={"title": f"{numeric_cols[0]} by {categorical_cols[0]}"},
                )

            # Bar chart for comparison
            return VisualizationData(
                type="bar",
                data={
                    "x": df[categorical_cols[0]].tolist(),
                    "y": df[numeric_cols[0]].tolist(),
                    "labels": [categorical_cols[0], numeric_cols[0]],
                },
                config={
                    "title": f"{numeric_cols[0]} by {categorical_cols[0]}",
                    "x_label": categorical_cols[0],
                    "y_label": numeric_cols[0],
                },
            )

        # Multiple columns or large dataset - table
        if len(df.columns) > 2 or len(df) > 50:
            # Limit table to first 50 rows
            table_data = df.head(50).to_dict("records")
            return VisualizationData(
                type="table",
                data={"records": table_data, "total_rows": len(df)},
                config={"title": "Query Results"},
            )

        # Default: table for other cases
        return VisualizationData(
            type="table",
            data={"records": df.to_dict("records")},
            config={"title": "Query Results"},
        )
