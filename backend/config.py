"""
API Configuration
================

Configuration settings for the Bharat Trust Engine APIs.
"""

import os
from typing import Optional

class Settings:
    """Application settings."""
    
    # Database settings
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL", 
        "postgresql://trust_user:trust_password@localhost:5432/bharat_trust_engine"
    )
    
    # Redis settings
    REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    
    # API settings
    API_HOST: str = os.getenv("API_HOST", "0.0.0.0")
    API_PORT: int = int(os.getenv("API_PORT", "8000"))
    TRUST_API_PORT: int = int(os.getenv("TRUST_API_PORT", "8000"))
    SELLER_API_PORT: int = int(os.getenv("SELLER_API_PORT", "8001"))
    
    # Security settings
    SECRET_KEY: str = os.getenv("SECRET_KEY", "bharat-trust-engine-secret-key-2024")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS settings
    ALLOWED_ORIGINS: list = [
        "http://localhost:3000",  # React frontend
        "http://localhost:8501",  # Streamlit dashboard
        "http://localhost:8000",  # Trust API
        "http://localhost:8001",  # Seller API
    ]
    
    # ML Model settings
    MODEL_CACHE_SIZE: int = 100
    BATCH_SIZE: int = 32
    MAX_PROCESSING_TIME_SECONDS: int = 30
    
    # Feature flags
    ENABLE_ML_PROCESSING: bool = os.getenv("ENABLE_ML_PROCESSING", "true").lower() == "true"
    ENABLE_REDIS_CACHE: bool = os.getenv("ENABLE_REDIS_CACHE", "true").lower() == "true"
    ENABLE_FRAUD_DETECTION: bool = os.getenv("ENABLE_FRAUD_DETECTION", "true").lower() == "true"
    
    # Logging settings
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    class Config:
        case_sensitive = True

# Global settings instance
settings = Settings()


def get_database_url() -> str:
    """Get configured database URL."""
    return settings.DATABASE_URL


def get_redis_url() -> str:
    """Get configured Redis URL.""" 
    return settings.REDIS_URL


def is_development() -> bool:
    """Check if running in development mode."""
    return os.getenv("ENVIRONMENT", "development") == "development"


def is_production() -> bool:
    """Check if running in production mode."""
    return os.getenv("ENVIRONMENT") == "production"