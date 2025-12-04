from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application configuration using Pydantic Settings."""
    
    # App metadata
    app_title: str = "Meeting Scheduler API"
    app_version: str = "1.0.0"
    debug: bool = False
    
    # Database configuration
    database_url: str = "sqlite:///./meeting_scheduler.db"
    
    # CORS
    cors_origins: list[str] = ["http://localhost", "http://localhost:3000", "http://localhost:8080"]
    cors_allow_credentials: bool = True
    cors_allow_methods: list[str] = ["*"]
    cors_allow_headers: list[str] = ["*"]
    
    # API
    api_prefix: str = "/api/v1"
    
    class Config:
        env_file = ".env"
        case_sensitive = False


settings = Settings()
