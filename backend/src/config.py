"""
Configuration management for SQL Agent backend.
Loads settings from environment variables and service account credentials.
"""

import os
import json
from pathlib import Path
from typing import List, Optional
from pydantic_settings import BaseSettings
from pydantic import Field, validator
import logging

logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Database Configuration
    DATABASE_PATH: str = Field(
        default="../data/flight.db",
        description="Path to SQLite database file"
    )
    
    # Google Cloud / Gemini Configuration
    GCP_SERVICE_ACCOUNT_PATH: str = Field(
        default="../credentials/service-account-shared.json",
        description="Path to GCP service account JSON file"
    )
    
    GCP_PROJECT_ID: Optional[str] = Field(
        default=None,
        description="GCP Project ID (auto-loaded from service account)"
    )
    
    # LLM Configuration
    LLM_MODEL: str = Field(
        default="gemini-2.0-flash-exp",
        description="Gemini model to use for queries"
    )
    
    LLM_TEMPERATURE: float = Field(
        default=0.0,
        description="LLM temperature (0 for deterministic SQL generation)"
    )
    
    # API Configuration
    MAX_QUERY_RESULTS: int = Field(
        default=1000,
        description="Maximum number of rows to return from SQL queries"
    )
    
    QUERY_TIMEOUT_SECONDS: int = Field(
        default=30,
        description="Maximum time allowed for query execution"
    )
    
    # CORS Configuration
    CORS_ORIGINS: List[str] = Field(
        default=["http://localhost:8501", "http://localhost:3000"],
        description="Allowed CORS origins"
    )
    
    # Logging
    LOG_LEVEL: str = Field(
        default="INFO",
        description="Logging level (DEBUG, INFO, WARNING, ERROR)"
    )
    
    # Internal cache for service account info
    _service_account_info: Optional[dict] = None
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        case_sensitive = True
    
    @validator("DATABASE_PATH")
    def validate_database_path(cls, v):
        """Validate that database file exists."""
        db_path = Path(v)
        if not db_path.exists():
            logger.warning(f"Database file not found at: {v}")
            # Don't raise error here - allow database to be created
        return v
    
    @validator("GCP_SERVICE_ACCOUNT_PATH")
    def validate_service_account_path(cls, v):
        """Validate that service account file exists."""
        sa_path = Path(v)
        if not sa_path.exists():
            raise ValueError(f"Service account file not found at: {v}")
        return v
    
    def load_service_account_info(self) -> dict:
        """
        Load and cache GCP service account credentials.
        
        Returns:
            dict: Service account JSON content
            
        Raises:
            ValueError: If file doesn't exist or is invalid JSON
        """
        if self._service_account_info is not None:
            return self._service_account_info
        
        try:
            sa_path = Path(self.GCP_SERVICE_ACCOUNT_PATH)
            
            if not sa_path.exists():
                raise ValueError(f"Service account file not found: {self.GCP_SERVICE_ACCOUNT_PATH}")
            
            with open(sa_path, 'r') as f:
                self._service_account_info = json.load(f)
            
            # Extract project ID if not already set
            if not self.GCP_PROJECT_ID and 'project_id' in self._service_account_info:
                self.GCP_PROJECT_ID = self._service_account_info['project_id']
                logger.info(f"Loaded GCP project ID: {self.GCP_PROJECT_ID}")
            
            logger.info(f"Successfully loaded service account from: {self.GCP_SERVICE_ACCOUNT_PATH}")
            return self._service_account_info
            
        except json.JSONDecodeError as e:
            raise ValueError(f"Invalid JSON in service account file: {e}")
        except Exception as e:
            raise ValueError(f"Failed to load service account: {e}")
    
    def get_gemini_api_endpoint(self, model_name: Optional[str] = None) -> str:
        """
        Construct Gemini API endpoint URL.
        
        Args:
            model_name: Override default model name
            
        Returns:
            str: Complete API endpoint URL
        """
        model = model_name or self.LLM_MODEL
        project_id = self.GCP_PROJECT_ID
        
        if not project_id:
            # Try to load from service account
            sa_info = self.load_service_account_info()
            project_id = sa_info.get('project_id')
            
        if not project_id:
            raise ValueError("GCP_PROJECT_ID not configured and not found in service account")
        
        return (
            f"https://aiplatform-genai1.p.googleapis.com/v1/"
            f"projects/{project_id}/locations/global/"
            f"publishers/google/models/{model}:generateContent"
        )


# Global settings instance
settings = Settings()


def get_settings() -> Settings:
    """
    Get application settings instance.
    
    Returns:
        Settings: Application configuration
    """
    return settings
