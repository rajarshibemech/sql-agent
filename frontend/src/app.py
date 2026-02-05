"""Streamlit chat interface for SQL Query Chatbot."""

import sys
import logging
from pathlib import Path
from datetime import datetime
import streamlit as st

# Configure logging
logger = logging.getLogger(__name__)

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent))

from services.api_client import APIClient
from components.visualization import render_chart

# Page configuration
st.set_page_config(
    page_title="Flight Data Chatbot",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="expanded",
)

# Custom CSS
st.markdown(
    """
    <style>
    .stChatMessage {
        padding: 1rem;
        border-radius: 0.5rem;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []

if "api_client" not in st.session_state:
    st.session_state.api_client = APIClient()

if "triggered_query" not in st.session_state:
    st.session_state.triggered_query = None

# Title and description
st.title("✈️ Flight Data Chatbot")
st.caption("Ask questions about Houston airport flight data in natural language")

# Check backend health
with st.spinner("Connecting to backend..."):
    health = st.session_state.api_client.health_check()

if health.get("status") != "healthy":
    st.error(
        "⚠️ **Backend service unavailable**\n\n"
        "Please ensure the backend is running:\n"
        "```bash\n"
        "cd backend\n"
        "uvicorn src.main:app --reload\n"
        "```"
    )
    st.stop()

# Sidebar with examples and info
with st.sidebar:
    st.header("📋 Example Queries")

    examples_data = st.session_state.api_client.get_examples()

    for category_data in examples_data.get("examples", []):
        st.subheader(category_data["category"])
        for query in category_data["queries"]:
            if st.button(query, key=f"example_{query}", use_container_width=True):
                # Set flag to process this query (no st.rerun() - let Streamlit handle it)
                st.session_state.triggered_query = query

    st.divider()
    st.caption("💡 **Tip**: You can ask about delays, routes, airlines, and time patterns.")

# Display chat messages
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.write(message["content"])

        # Render visualization if present
        if message.get("visualization"):
            render_chart(message["visualization"])

        # Show SQL query in expander (for assistant messages)
        if message["role"] == "assistant" and message.get("sql_query"):
            with st.expander("🔍 View SQL Query"):
                st.code(message["sql_query"], language="sql")

# Chat input - always show it
user_input = st.chat_input("Ask a question about flight data...")

# Determine which prompt to use
prompt = None
if st.session_state.triggered_query:
    # Use triggered query from example button
    prompt = st.session_state.triggered_query
    st.session_state.triggered_query = None  # Reset flag
elif user_input:
    # Use user input from chat box
    prompt = user_input

# Process the prompt if available
if prompt:
    # Add user message to chat
    st.session_state.messages.append(
        {
            "role": "user",
            "content": prompt,
            "timestamp": datetime.now(),
        }
    )

    # Display user message
    with st.chat_message("user"):
        st.write(prompt)

    # Get response from backend
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = st.session_state.api_client.query(prompt)

            if response["status"] == "success":
                # Display answer
                st.write(response["answer"])

                # Build visualization from backend data if provided
                visualization = None
                if response.get("visualization"):
                    # Already in VisualizationData format from backend
                    visualization = response["visualization"]
                    render_chart(visualization)
                    logger.debug(f"Rendered visualization: {visualization.get('type')}")

                # Show SQL query in expander
                if response.get("sql_query"):
                    with st.expander("🔍 View SQL Query"):
                        st.code(response["sql_query"], language="sql")

                # Show execution time
                if response.get("execution_time_ms"):
                    st.caption(f"⚡ Executed in {response['execution_time_ms']}ms")

                # Add to message history
                st.session_state.messages.append(
                    {
                        "role": "assistant",
                        "content": response["answer"],
                        "visualization": visualization,
                        "sql_query": response.get("sql_query"),
                        "timestamp": datetime.now(),
                    }
                )

            else:
                # Handle error
                error = response.get("error", {})
                error_msg = error.get("message", "Unknown error occurred")
                st.error(f"❌ **Error**: {error_msg}")

                # Show error details if available
                if error.get("details"):
                    with st.expander("Error Details"):
                        st.text(error["details"])

# Clear chat button in sidebar
with st.sidebar:
    st.divider()
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.rerun()

# Footer
st.divider()
st.caption(
    "Built with ❤️ using FastAPI, LangChain, and Streamlit | "
    f"Backend: {health.get('database', 'unknown')} | "
    f"LLM: {health.get('llm_service', 'unknown')}"
)
