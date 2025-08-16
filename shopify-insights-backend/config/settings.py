# config/settings.py
import os
from typing import Optional
from pydantic_settings import BaseSettings  # Fixed import

class Settings(BaseSettings):
    """Application settings using Pydantic for validation and environment variable loading"""
    
    # API Configuration
    API_TITLE: str = "Shopify Store Insights API"
    API_VERSION: str = "1.0.0"
    DEBUG: bool = False
    
    # Database Configuration
    DB_HOST: str = "localhost"
    DB_PORT: int = 3307  # Updated to match your Docker setup
    DB_USER: str = "shopify_user"
    DB_PASSWORD: str = "shopify_password"
    DB_NAME: str = "shopify_insights"
    
    # AI Configuration - Gemini API
    GEMINI_API_KEY: str = ""  # You'll need to provide this
    
    # CORS Configuration
    CORS_ORIGINS: list = [
        "http://localhost:3000",
        "http://localhost:5173", 
        "http://localhost:8080",  # Added for your React frontend
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "http://127.0.0.1:8080"   # Added for your React frontend
    ]
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 3600  # 1 hour in seconds
    
    # Scraping Configuration
    REQUEST_TIMEOUT: int = 30  # seconds
    MAX_CONCURRENT_REQUESTS: int = 5
    REQUEST_DELAY: float = 0.5  # seconds between requests
    
    # Cache Configuration
    CACHE_EXPIRY_HOURS: int = 24  # How long to cache analysis results
    
    # Logging Configuration
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    class Config:
        env_file = ".env"
        case_sensitive = True

# Create global settings instance
settings = Settings()

# Validation
def validate_settings():
    """Validate critical settings"""
    errors = []
    
    if not settings.GEMINI_API_KEY:
        errors.append("GEMINI_API_KEY is required for AI processing")
    
    if not settings.DB_NAME:
        errors.append("DB_NAME is required")
    
    if errors:
        raise ValueError(f"Configuration errors: {', '.join(errors)}")

# Database URL for connection
def get_database_url() -> str:
    """Get complete database URL"""
    return f"mysql://{settings.DB_USER}:{settings.DB_PASSWORD}@{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"