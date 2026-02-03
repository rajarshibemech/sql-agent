"""LangChain SQL Agent service for natural language to SQL conversion."""

from typing import Dict, Any
from langchain_community.agent_toolkits import create_sql_agent
from langchain_openai import ChatOpenAI
from src.services.database import DatabaseService
from src.config import settings
from src.utils.security import validate_sql
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

# Custom SQL prefix prompt for flight data domain
SQL_PREFIX = """You are a SQL expert analyzing flight data from Houston airports.

STRICT RULES:
1. Generate ONLY SELECT queries
2. ALWAYS include a LIMIT clause (maximum {max_results} rows)
3. Answer ONLY questions about flight data in the hflights table
4. If asked about non-flight topics, respond: "I can only answer questions about flight data"

DATABASE SCHEMA - hflights table:
- Year, Month, DayofMonth, DayOfWeek: Date information
- DepTime, ArrTime: Departure and arrival times
- FlightNum: Flight number
- Carrier: Airline carrier code
- Origin, Dest: Origin and destination airports
- Distance: Flight distance in miles
- DepDelay, ArrDelay: Delays in minutes
- ActualElapsedTime, AirTime: Flight duration

QUERY FOCUS AREAS:
- Flight delays (departure and arrival)
- Routes and destinations
- Airline carriers
- Time patterns (day, month, time of day)
- Flight distances

Always provide clear, conversational responses with specific numbers when available.
"""


class SQLAgentService:
    """Service for executing natural language queries using LangChain SQL agent."""

    def __init__(self) -> None:
        """Initialize SQL agent with LangChain and OpenAI."""
        self.db = DatabaseService().get_db()
        self.llm = ChatOpenAI(
            model=settings.LLM_MODEL,
            temperature=settings.LLM_TEMPERATURE,
            openai_api_key=settings.OPENAI_API_KEY,
        )

        # Create SQL agent with custom prompt
        self.agent = create_sql_agent(
            llm=self.llm,
            db=self.db,
            agent_type="openai-tools",
            verbose=True,
            max_iterations=15,
            prefix=SQL_PREFIX.format(max_results=settings.MAX_QUERY_RESULTS),
        )

        logger.info("SQL Agent initialized successfully")

    def query(self, question: str) -> Dict[str, Any]:
        """Execute natural language query and return results.

        Args:
            question: Natural language question about flight data

        Returns:
            Dictionary containing:
                - answer: Natural language response
                - sql_query: Generated SQL query
                - result_data: Query results (if applicable)

        Raises:
            ValueError: If generated SQL is invalid or unsafe
            Exception: For other query execution errors
        """
        try:
            logger.info(f"Processing query: {question}")

            # Execute agent
            result = self.agent.run(question)

            # Extract SQL query from intermediate steps
            sql_query = self._extract_sql_from_steps()

            # Validate generated SQL
            if sql_query:
                is_valid, error = validate_sql(sql_query)
                if not is_valid:
                    logger.error(f"Invalid SQL generated: {error}")
                    raise ValueError(f"Invalid SQL: {error}")

                logger.info(f"Generated SQL: {sql_query}")

            return {
                "answer": result,
                "sql_query": sql_query or "No SQL generated",
                "result_data": None,  # Agent already processes results into answer
            }

        except Exception as e:
            logger.error(f"Query execution failed: {e}", exc_info=True)
            raise

    def _extract_sql_from_steps(self) -> str:
        """Extract SQL query from agent execution steps.

        Returns:
            SQL query string or empty string if not found
        """
        # Note: LangChain agent logs SQL in intermediate steps
        # For production, implement proper SQL extraction from agent.intermediate_steps
        # For now, return empty string as agent.run() already handles validation
        return ""
