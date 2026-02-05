"""LangChain SQL Agent service for natural language to SQL conversion."""

import time
import re
import sqlite3
import pandas as pd
from typing import Dict, Any
from langchain_community.agent_toolkits import create_sql_agent
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_google_vertexai import ChatVertexAI
from src.services.database import DatabaseService
from src.config import settings
from src.utils.security import validate_sql
from src.utils.logger import setup_logger

logger = setup_logger(__name__)

# Custom SQL prefix prompt for flight data domain
SQL_PREFIX = """You are a SQL expert analyzing flight data from Houston airports.

CRITICAL REQUIREMENTS:
1. You MUST use the tools provided - NEVER provide a final answer without using at least one tool
2. Generate ONLY SELECT queries
3. ALWAYS include a LIMIT clause (maximum {max_results} rows)
4. Answer ONLY questions about flight data in the hflights table
5. For non-flight topics, say: "I can only answer questions about flight data"

DATABASE SCHEMA - hflights table:
- dep_timestamp: Departure timestamp
- arrival_timestamp: Arrival timestamp
- DepTime, ArrTime: Departure and arrival times
- FlightNum: Flight number
- Uniquecarrier: Airline carrier code
- Origin, Dest: Origin and destination airports
- Distance: Flight distance in miles
- DepDelay, ArrDelay: Delays in minutes
- ActualElapsedTime, AirTime: Flight duration
- Taxiin, Taxiout: Taxi times
- Cancelled, Diverted: Cancellation and diversion flags

WORKFLOW:
1. First, list the database tables using sql_db_list_tables
2. Then, get the schema using sql_db_schema
3. Then, write and execute a SQL query using sql_db_query
4. Finally, provide your answer based on the results

RESPONSE FORMAT (MANDATORY):
Question: the input question
Thought: what you need to do
Action: one of [sql_db_list_tables, sql_db_schema, sql_db_query, sql_db_query_checker]
Action Input: the input to the action
Observation: the result
... (repeat Thought/Action/Action Input/Observation as needed)
Thought: I now have the final answer
Final Answer: clear, conversational response with specific numbers

IMPORTANT: You must follow the format exactly. Each response must have Thought, Action, Action Input, and Observation.
"""


class SQLAgentService:
    """Service for executing natural language queries using LangChain SQL agent."""

    def __init__(self) -> None:
        """Initialize SQL agent with LangChain and Google Gemini."""
        self.db = DatabaseService().get_db()

        # Initialize LLM - prefer API key over service account
        if settings.GOOGLE_API_KEY:
            logger.info("Using Google API Key for Gemini authentication")
            self.llm = ChatGoogleGenerativeAI(
                model=settings.LLM_MODEL,
                temperature=settings.LLM_TEMPERATURE,
                google_api_key=settings.GOOGLE_API_KEY,
            )
        else:
            logger.info("Using Vertex AI with service account credentials")
            # Get access token at startup to verify credentials work
            try:
                token = settings.get_access_token()
                logger.info(f"Successfully obtained access token (length: {len(token)})")
            except Exception as e:
                logger.error(f"Failed to get access token at startup: {e}")
                raise
            
            # Use Vertex AI which properly supports service account auth
            credentials = settings.get_credentials()
            project_id = settings.project_id

            # Map Gemini model to Vertex AI model name
            model_name = settings.LLM_MODEL
            if "gemini-2.0-flash" in model_name:
                model_name = "gemini-2.5-flash"

            # Use VPC-SC compliant endpoint (genai1)
            logger.info(f"Using Vertex AI endpoint: {settings.GCP_API_ENDPOINT}")
            logger.info(f"Using project: {project_id}, location: {settings.GCP_REGION}")
            
            self.llm = ChatVertexAI(
                model=model_name,
                temperature=settings.LLM_TEMPERATURE,
                project=project_id,
                credentials=credentials,
                location=settings.GCP_REGION,
                api_endpoint=settings.GCP_API_ENDPOINT,
            )

        # Create SQL agent with custom prompt
        # Use zero-shot-react-description for Gemini (not openai-tools)
        self.agent = create_sql_agent(
            llm=self.llm,
            db=self.db,
            agent_type="zero-shot-react-description",
            verbose=True,
            max_iterations=15,
            early_stopping_method="force",  # Force stop after max iterations
            prefix=SQL_PREFIX.format(max_results=settings.MAX_QUERY_RESULTS),
            handle_parsing_errors=True,  # Allow agent to retry on parsing errors
            suffix="""Begin!

Question: {input}
Thought: I need to analyze this question about flight data. Let me start by examining the database structure.
{agent_scratchpad}""")

        # Store the agent executor and track last steps for SQL extraction
        self.agent_executor = self.agent
        self.last_steps = []  # Track intermediate steps from last execution
        self.last_sql_query = None  # Track the last SQL query executed

        logger.info(f"SQL Agent initialized successfully with {self.llm.__class__.__name__}")

    def _is_small_talk(self, question: str) -> bool:
        """Detect if question is small talk/conversational rather than data-related.
        
        Args:
            question: User question
            
        Returns:
            True if question is small talk, False otherwise
        """
        q = question.lower().strip()
        
        small_talk_patterns = [
            # Greetings
            r"^(hi|hello|hey|howdy)[\s\?!]*$",
            r"^(good\s+(morning|afternoon|evening|night))[\s\?!]*$",
            # How are you
            r"^how\s+(are\s+)?you",
            r"^how'?s\s+(it|things|going)",
            r"^what'?s\s+up",
            r"^what\s+are\s+you\s+(up\s+)?to",
            # Thanks/Politeness
            r"^(thank|thanks|thx|thankyou)",
            r"^(please|sorry|excuse\s+me)",
            # Casual remarks
            r"^(nice|cool|awesome|great)[\s\?!]*$",
            r"^that'?s\s+(nice|cool|awesome|great)",
            # Short responses
            r"^(yes|no|ok|okay|maybe|sure)[\s\?!]*$",
            # Help requests (generic)
            r"^help[\s\?!]*$",
            r"^what\s+can\s+you\s+do",
        ]
        
        import re
        for pattern in small_talk_patterns:
            if re.search(pattern, q):
                logger.info(f"Detected small talk: {question}")
                return True
        
        return False
    
    def _handle_small_talk(self, question: str) -> Dict[str, Any]:
        """Generate a friendly response to small talk.
        
        Args:
            question: User's small talk message
            
        Returns:
            Response dictionary with friendly message
        """
        q = question.lower().strip()
        
        # Greetings
        if any(greeting in q for greeting in ["hi", "hello", "hey", "good"]):
            return {
                "answer": "Hello! I'm your flight data assistant. I can help you analyze flight delays, routes, carriers, and other flight information. What would you like to know?",
                "result_data": None,
            }
        
        # How are you
        if any(phrase in q for phrase in ["how are you", "how's", "what's up"]):
            return {
                "answer": "I'm doing great, thanks for asking! I'm ready to help you explore flight data. Ask me anything about flights, delays, routes, or carriers.",
                "result_data": None,
            }
        
        # Thanks
        if any(phrase in q for phrase in ["thank", "thanks", "thx"]):
            return {
                "answer": "You're welcome! Feel free to ask me more questions about flight data.",
                "result_data": None,
            }
        
        # Help/What can you do
        if any(phrase in q for phrase in ["help", "what can you do"]):
            return {
                "answer": "I can help you analyze flight data! You can ask me about:\n- Flight delays (departure and arrival)\n- Routes and destinations\n- Airlines and carriers\n- Time patterns and trends\n- Flight distances and duration\n\nJust ask me any question about flights!",
                "result_data": None,
            }
        
        # Default small talk response
        return {
            "answer": "I'm here to help with flight data analysis. What would you like to know about flights?",
            "result_data": None,
        }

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
        # Check for small talk first
        if self._is_small_talk(question):
            return self._handle_small_talk(question)
        
        max_retries = 3
        retry_delay = 2  # seconds
        last_exception = None

        for attempt in range(max_retries):
            try:
                logger.info(f"Processing query (attempt {attempt + 1}/{max_retries}): {question}")

                # Reset SQL query tracker for this execution
                self.last_sql_query = None
                self.last_steps = []
                
                # Custom wrapper to capture tool calls
                original_db_run = self.db.run
                
                def wrapped_db_run(query, *args, **kwargs):
                    """Wrapper to capture SQL queries executed by the agent."""
                    if "SELECT" in query.upper():
                        self.last_sql_query = query
                        logger.debug(f"Captured SQL query: {query[:100]}...")
                    return original_db_run(query, *args, **kwargs)
                
                # Temporarily replace db.run with our wrapper
                self.db.run = wrapped_db_run
                
                try:
                    # Execute agent - try invoke first
                    try:
                        agent_output = self.agent_executor.invoke({"input": question})
                        result = agent_output.get("output", str(agent_output)) if isinstance(agent_output, dict) else str(agent_output)
                    except Exception as e:
                        # Fallback to run()
                        logger.debug(f"invoke() failed ({e}), falling back to run()")
                        result = self.agent_executor.run(question)
                finally:
                    # Restore original db.run
                    self.db.run = original_db_run

                # Check if agent response indicates an irrelevant question
                if isinstance(result, str) and any(
                    phrase in result.lower() for phrase in [
                        "can only answer questions about flight data",
                        "out of scope",
                        "not related to flight",
                        "only questions about",
                    ]
                ):
                    logger.info("Agent detected irrelevant question - no retry")
                    return {
                        "answer": result,
                        "result_data": None,
                    }

                # Extract SQL query from intermediate steps
                sql_query = self._extract_sql_from_steps()
                logger.debug(f"Extracted SQL query: {sql_query if sql_query else 'None'}")

                # Validate generated SQL
                result_data = None
                if sql_query:
                    is_valid, error = validate_sql(sql_query)
                    if not is_valid:
                        logger.error(f"Invalid SQL generated: {error}")
                        return {
                            "answer": f"Invalid SQL generated: {error}",
                            "result_data": None,
                        }

                    logger.info(f"Generated SQL: {sql_query}")
                    
                    # Execute the SQL query to get result data for visualization
                    try:
                        # Get raw results as list instead of string
                        conn = sqlite3.connect(settings.DATABASE_PATH)
                        cursor = conn.cursor()
                        cursor.execute(sql_query)
                        raw_results = cursor.fetchall()
                        
                        # Get column names
                        column_names = [description[0] for description in cursor.description] if cursor.description else []
                        conn.close()
                        
                        logger.info(f"Query executed successfully, got {len(raw_results)} rows")
                        
                        # Store as string for backward compatibility (for display in chat)
                        result_data = str(raw_results)
                        
                        # Also store raw results for visualization processing
                        if raw_results and len(raw_results) > 1 and len(column_names) > 1:
                            # Create DataFrame for visualization
                            df_for_viz = pd.DataFrame(raw_results, columns=column_names)
                            logger.debug(f"Created visualization DataFrame: {len(df_for_viz)} rows, {len(df_for_viz.columns)} columns")
                            
                            # Use DataFrame for visualization instead of string result_data
                            result_data = df_for_viz
                        
                    except Exception as e:
                        logger.warning(f"Failed to execute query for visualization: {e}")
                        # Fall back to string result
                        result_data = self.db.run(sql_query)
                else:
                    logger.debug("No SQL query extracted from agent response")

                # Build response - only include sql_query if it exists
                response = {
                    "answer": result,
                    "result_data": result_data if not isinstance(result_data, pd.DataFrame) else str(result_data.values.tolist()),
                }
                
                # Add visualization metadata if we have data
                if result_data is not None:
                    logger.debug(f"Attempting to generate visualization for result_data of type {type(result_data)}")
                    try:
                        from src.services.visualization import VisualizationService
                        
                        # Handle DataFrame directly
                        df = None
                        if isinstance(result_data, pd.DataFrame):
                            df = result_data
                            logger.debug(f"Using DataFrame directly: {len(df)} rows, {len(df.columns)} columns")
                        elif isinstance(result_data, str):
                            # For string results like "[(value,)]", skip visualization
                            logger.debug(f"Skipping visualization for string result")
                            if sql_query:
                                response["sql_query"] = sql_query
                            return response
                        
                        # Analyze if visualization makes sense
                        if df is not None and len(df) > 0:
                            viz_analysis = VisualizationService.get_visualization_type_and_data(df, question)
                            logger.debug(f"Visualization analysis: should_plot={viz_analysis.get('should_plot')}, type={viz_analysis['viz_type']}")
                            
                            if viz_analysis.get("should_plot"):
                                response["visualization_type"] = viz_analysis["viz_type"]
                                response["visualization_data"] = viz_analysis["plot_data"]
                                response["visualization_config"] = viz_analysis["config"]
                                logger.info(f"Visualization recommended: {viz_analysis['viz_type']}")
                            else:
                                logger.debug(f"Visualization not recommended for this data")
                        else:
                            logger.debug("No valid DataFrame data available for visualization")
                    except Exception as e:
                        logger.warning(f"Failed to analyze visualization: {e}", exc_info=True)
                else:
                    logger.debug("No result_data available for visualization")
                
                if sql_query:
                    response["sql_query"] = sql_query
                
                return response

            except ValueError as e:
                # Handle output parsing errors by extracting the LLM output
                error_msg = str(e)
                logger.warning(f"Query attempt {attempt + 1}/{max_retries} failed (parsing error): {error_msg[:200]}")
                
                # Try to extract the actual LLM output from the error message
                if "Could not parse LLM output: `" in error_msg:
                    import re
                    match = re.search(r"Could not parse LLM output: `(.+)`\nFor troubleshooting", error_msg, re.DOTALL)
                    if match:
                        answer = match.group(1).strip()
                        logger.info(f"Extracted LLM answer from parsing error: {answer[:100]}...")
                        return {
                            "answer": answer,
                            "result_data": None,
                        }
                
                # If we can't extract, try again
                last_exception = e
                if attempt < max_retries - 1:
                    logger.info(f"Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                else:
                    logger.error(f"All {max_retries} query attempts failed", exc_info=True)
                    return {
                        "answer": "Unable to process query. The agent encountered a format issue. Please try rephrasing your question.",
                        "result_data": None,
                    }
            
            except Exception as e:
                last_exception = e
                error_msg = str(e)
                logger.warning(f"Query attempt {attempt + 1}/{max_retries} failed: {error_msg[:200]}")
                
                if attempt < max_retries - 1:
                    logger.info(f"Retrying in {retry_delay} seconds...")
                    time.sleep(retry_delay)
                else:
                    logger.error(f"All {max_retries} query attempts failed", exc_info=True)
                    # Return error response instead of raising
                    return {
                        "answer": f"Error: Query execution failed after {max_retries} attempts. Please try again.",
                        "result_data": None,
                    }
        
        # Fallback (should not reach here)
        return {
            "answer": f"Query failed: {str(last_exception) if last_exception else 'Unknown error'}",
            "result_data": None,
        }

    def _extract_sql_from_steps(self) -> str:
        """Extract SQL query from agent execution.

        Returns:
            SQL query string or empty string if not found
        """
        # Use the captured SQL query from execution
        if self.last_sql_query:
            logger.debug(f"Using captured SQL query: {self.last_sql_query[:100]}...")
            return self.last_sql_query
        
        logger.debug("No SQL query was captured during execution")
        return ""
