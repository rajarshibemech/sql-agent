"""Configuration management using Pydantic Settings."""

import json
from pathlib import Path
from typing import List, Optional
from pydantic_settings import BaseSettings
from google.oauth2 import service_account
from google.auth.transport.requests import Request


class Settings(BaseSettings):
    """Application configuration settings.

    All settings can be configured via environment variables or .env file.
    """

    # Database Configuration
    DATABASE_PATH: str = "../data/flight.db"

    # GCP Configuration
    GCP_SERVICE_ACCOUNT_PATH: str = "../credentials/service-account-shared.json"
    GOOGLE_API_KEY: Optional[str] = None
    GCP_REGION: str = "global"  # Use 'global' for genai1 endpoint
    # VPC Service Controls endpoint - use genai1 endpoint for VPC-SC compliance
    GCP_API_ENDPOINT: str = "aiplatform-genai1.p.googleapis.com"
    GCP_PROJECT_OVERRIDE: Optional[str] = "prj-shared-connectivity-rg-001"  # Override project for VPC-SC

    # LLM Configuration
    LLM_MODEL: str = "gemini-2.5-flash-lite"
    LLM_TEMPERATURE: float = 0.0

    # Query Configuration
    MAX_QUERY_RESULTS: int = 1000
    QUERY_TIMEOUT_SECONDS: int = 30

    # Logging Configuration
    LOG_LEVEL: str = "INFO"

    # CORS Configuration
    CORS_ORIGINS: List[str] = ["http://localhost:8501"]
    
    # Cache for credentials
    _service_account_info: Optional[dict] = None
    _credentials: Optional[service_account.Credentials] = None

    class Config:
        """Pydantic configuration."""
        env_file = ".env"
        env_file_encoding = "utf-8"
    
    def load_service_account_info(self) -> dict:
        """Load and cache GCP service account credentials from JSON file."""
        if self._service_account_info is None:
            path = Path(self.GCP_SERVICE_ACCOUNT_PATH)
            if not path.exists():
                raise FileNotFoundError(
                    f"Service account file not found: {path.absolute()}"
                )
            with open(path, 'r') as f:
                self._service_account_info = json.load(f)
        return self._service_account_info
    
    def get_credentials(self) -> service_account.Credentials:
        """Get GCP service account credentials with required scopes."""
        if self._credentials is None:
            info = self.load_service_account_info()
            # Add required scopes for Vertex AI access
            scopes = ['https://www.googleapis.com/auth/cloud-platform']
            self._credentials = service_account.Credentials.from_service_account_info(
                info, scopes=scopes
            )
        return self._credentials
    
    @property
    def project_id(self) -> str:
        """Extract GCP project ID from service account or use override."""
        # Use project override if specified (for VPC-SC)
        if self.GCP_PROJECT_OVERRIDE:
            return self.GCP_PROJECT_OVERRIDE
        info = self.load_service_account_info()
        return info.get('project_id', '')
    
    def get_gemini_api_endpoint(self, model_name: Optional[str] = None) -> str:
        """Construct Gemini API endpoint URL."""
        model = model_name or self.LLM_MODEL
        return f"https://generativelanguage.googleapis.com/v1beta/models/{model}"
    
    def get_access_token(self) -> str:
        """Get a fresh access token from service account credentials.
        
        Returns:
            Access token string that can be used for API authentication
        """
        credentials = self.get_credentials()
        # Refresh credentials to get a valid token
        credentials.refresh(Request())
        return credentials.token


# Global settings instance
settings = Settings()
