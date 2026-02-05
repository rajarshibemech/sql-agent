"""Visualization rendering components using Plotly."""

from typing import Dict, Any
import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
import logging

logger = logging.getLogger(__name__)


def render_chart(viz_data: Dict[str, Any]) -> None:
    """Render visualization based on type and data.

    Args:
        viz_data: Visualization data dictionary with type, data, and config
    """
    if not viz_data:
        logger.debug("No visualization data provided")
        return

    viz_type = viz_data.get("type")
    data = viz_data.get("data", {})
    config = viz_data.get("config", {})

    logger.info(f"Rendering visualization: type={viz_type}, has_data={bool(data)}")

    # No visualization needed
    if viz_type == "none" or not data:
        logger.debug("Visualization type is 'none' or no data provided")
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
            logger.warning(f"Unknown visualization type: {viz_type}")

    except Exception as e:
        st.error(f"Error rendering {viz_type} chart: {str(e)}")
        logger.error(f"Error rendering {viz_type} chart: {e}", exc_info=True)


def _render_bar_chart(data: Dict[str, Any], config: Dict[str, str]) -> None:
    """Render bar chart."""
    x_data = data.get("x", [])
    y_data = data.get("y", [])
    
    if not x_data or not y_data:
        st.warning("Insufficient data for bar chart")
        return
    
    logger.debug(f"Bar chart: {len(x_data)} categories, {len(y_data)} values")
    
    fig = px.bar(
        x=x_data,
        y=y_data,
        title=config.get("title", "Bar Chart"),
        labels={
            "x": config.get("x_label", "Category"),
            "y": config.get("y_label", "Value"),
        },
    )
    fig.update_layout(
        xaxis_title=config.get("x_label", "Category"),
        yaxis_title=config.get("y_label", "Value"),
        showlegend=False,
    )
    st.plotly_chart(fig, use_container_width=True)


def _render_line_chart(data: Dict[str, Any], config: Dict[str, str]) -> None:
    """Render line chart."""
    x_data = data.get("x", [])
    y_data = data.get("y", [])
    
    if not x_data or not y_data:
        st.warning("Insufficient data for line chart")
        return
    
    logger.debug(f"Line chart: {len(x_data)} points")
    
    fig = px.line(
        x=x_data,
        y=y_data,
        title=config.get("title", "Line Chart"),
        labels={
            "x": config.get("x_label", "X-axis"),
            "y": config.get("y_label", "Y-axis"),
        },
        markers=True,
    )
    fig.update_layout(
        xaxis_title=config.get("x_label", "X-axis"),
        yaxis_title=config.get("y_label", "Y-axis"),
        showlegend=False,
    )
    st.plotly_chart(fig, use_container_width=True)


def _render_pie_chart(data: Dict[str, Any], config: Dict[str, str]) -> None:
    """Render pie chart."""
    labels = data.get("labels", [])
    values = data.get("values", [])
    
    if not labels or not values:
        st.warning("Insufficient data for pie chart")
        return
    
    logger.debug(f"Pie chart: {len(labels)} segments")
    
    fig = px.pie(
        names=labels,
        values=values,
        title=config.get("title", "Pie Chart"),
    )
    fig.update_traces(textposition='inside', textinfo='percent+label')
    st.plotly_chart(fig, use_container_width=True)


def _render_table(data: Dict[str, Any], config: Dict[str, str]) -> None:
    """Render data table."""
    records = data.get("records", [])
    
    if not records:
        st.info("No data to display")
        return
    
    logger.debug(f"Table: {len(records)} rows")
    
    try:
        df = pd.DataFrame(records)
        
        # Display table with title if provided
        title = config.get("title")
        if title:
            st.subheader(title)
        
        st.dataframe(df, use_container_width=True, hide_index=True)

        # Show truncation notice if applicable
        total_rows = data.get("total_rows")
        if total_rows and total_rows > len(records):
            st.caption(f"📊 Showing {len(records)} of {total_rows} total rows")
    except Exception as e:
        st.error(f"Error displaying table: {e}")
        logger.error(f"Error displaying table: {e}", exc_info=True)

