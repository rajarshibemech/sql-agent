"""Database connection management using LangChain."""

from typing import Optional
from langchain_community.utilities import SQLDatabase
from src.config import settings
from src.utils.logger import setup_logger

logger = setup_logger(__name__)


class DatabaseService:
    """Singleton database service for managing SQLite connection.

    Uses LangChain's SQLDatabase utility for SQL agent integration.
    """

    _instance: Optional["DatabaseService"] = None
    _db: Optional[SQLDatabase] = None

    def __new__(cls) -> "DatabaseService":
        """Ensure only one instance exists (Singleton pattern)."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialize()
        return cls._instance

    def _initialize(self) -> None:
        """Initialize database connection."""
        try:
            db_uri = f"sqlite:///{settings.DATABASE_PATH}"
            self._db = SQLDatabase.from_uri(db_uri)
            logger.info(f"Connected to database: {settings.DATABASE_PATH}")
            
            # Log available tables
            tables = self._db.get_usable_table_names()
            logger.info(f"Available tables: {tables}")
            
        except Exception as e:
            logger.error(f"Database connection failed: {e}")
            raise

    def get_db(self) -> SQLDatabase:
        """Get the database instance.

        Returns:
            SQLDatabase instance

        Raises:
            RuntimeError: If database not initialized
        """
        if self._db is None:
            raise RuntimeError("Database not initialized")
        return self._db

    def test_connection(self) -> bool:
        """Test database connection with a simple query.

        Returns:
            True if connection successful, False otherwise
        """
        try:
            result = self._db.run("SELECT 1")
            logger.debug(f"Connection test result: {result}")
            return True
        except Exception as e:
            logger.error(f"Connection test failed: {e}")
            return False
