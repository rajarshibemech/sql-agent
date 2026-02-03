"""Visualization rendering components using Plotly."""

from typing import Dict, Any
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd


def render_chart(viz_data: Dict[str, Any]) -> None:
    """Render visualization based on type and data.

    Args:
        viz_data: Visualization data dictionary with type, data, and config
    """
    if not viz_data:
        return

    viz_type = viz_data.get("type")
    data = viz_data.get("data", {})
    config = viz_data.get("config", {})

    # No visualization needed
    if viz_type == "none" or not data:
        return

    try:
        if viz_type == "bar":
            _render_bar_chart(data, config)

        elif viz_type == "line":
            _render_line_chart(data, config)

        elif viz_type == "pie":
            _render_pie_chart(data, config)

        elif viz_type == "table":
            _render_table(data, config)

        else:
            st.warning(f"Unknown visualization type: {viz_type}")

    except Exception as e:
        st.error(f"Error rendering visualization: {e}")


def _render_bar_chart(data: Dict[str, Any], config: Dict[str, str]) -> None:
    """Render bar chart."""
    fig = px.bar(
        x=data.get("x", []),
        y=data.get("y", []),
        title=config.get("title", ""),
        labels={
            "x": config.get("x_label", ""),
            "y": config.get("y_label", ""),
        },
    )
    fig.update_layout(
        xaxis_title=config.get("x_label", ""),
        yaxis_title=config.get("y_label", ""),
    )
    st.plotly_chart(fig, use_container_width=True)


def _render_line_chart(data: Dict[str, Any], config: Dict[str, str]) -> None:
    """Render line chart."""
    fig = px.line(
        x=data.get("x", []),
        y=data.get("y", []),
        title=config.get("title", ""),
        labels={
            "x": config.get("x_label", ""),
            "y": config.get("y_label", ""),
        },
    )
    fig.update_layout(
        xaxis_title=config.get("x_label", ""),
        yaxis_title=config.get("y_label", ""),
    )
    st.plotly_chart(fig, use_container_width=True)


def _render_pie_chart(data: Dict[str, Any], config: Dict[str, str]) -> None:
    """Render pie chart."""
    fig = px.pie(
        names=data.get("labels", []),
        values=data.get("values", []),
        title=config.get("title", ""),
    )
    st.plotly_chart(fig, use_container_width=True)


def _render_table(data: Dict[str, Any], config: Dict[str, str]) -> None:
    """Render data table."""
    records = data.get("records", [])
    if records:
        df = pd.DataFrame(records)
        st.dataframe(df, use_container_width=True)

        # Show truncation notice if applicable
        total_rows = data.get("total_rows")
        if total_rows and total_rows > len(records):
            st.caption(f"Showing {len(records)} of {total_rows} total rows")
