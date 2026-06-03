"""
Configuration for FastAPI Backend

This module contains configuration settings for the traffic prediction system API.
"""

import os
from typing import Optional
from pydantic import BaseSettings


class Settings(BaseSettings):
    """Application settings"""
    
    # API Configuration
    API_TITLE: str = "Traffic Prediction System API"
    API_DESCRIPTION: str = "Intelligent Urban Traffic Violation Prediction & Prevention Platform"
    API_VERSION: str = "1.0.0"
    API_PREFIX: str = "/api/v1"
    
    # Server Configuration
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = False
    RELOAD: bool = True
    
    # CORS Configuration
    ALLOWED_ORIGINS: list = [
        "http://localhost:3000",
        "http://127.0.0.1:3000",
        "http://localhost:3001",
        "http://127.0.0.1:3001"
    ]
    
    # Database Configuration
    DATABASE_URL: Optional[str] = None
    DATABASE_HOST: str = "localhost"
    DATABASE_PORT: int = 5432
    DATABASE_NAME: str = "traffic_db"
    DATABASE_USER: str = "traffic_user"
    DATABASE_PASSWORD: str = "traffic_pass"
    
    # Redis Configuration
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    
    # Security Configuration
    SECRET_KEY: str = "your-secret-key-here-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # Traffic Simulation Configuration
    DEFAULT_INTERSECTIONS: int = 20
    SIMULATION_TIME_STEPS: int = 30
    TRAFFIC_UPDATE_INTERVAL: int = 300  # seconds
    
    # ML Model Configuration
    MODEL_PATH: str = "ml_models"
    VIOLATION_MODEL_FILE: str = "random_forest_violation_predictor.pkl"
    
    # Heatmap Configuration
    HEATMAP_GRID_SIZE: int = 50
    HEATMAP_INTERPOLATION: str = "cubic"
    HEATMAP_COLOR_SCHEME: str = "viridis"
    HEATMAP_OPACITY: float = 0.7
    
    # Signal Optimization Configuration
    OPTIMIZATION_EPISODES: int = 100
    OPTIMIZATION_TIMEOUT: int = 300  # seconds
    MAX_CONCURRENT_OPTIMIZATIONS: int = 5
    
    # Logging Configuration
    LOG_LEVEL: str = "INFO"
    LOG_FILE: str = "logs/api.log"
    LOG_FORMAT: str = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    
    # Cache Configuration
    CACHE_TTL: int = 300  # seconds
    CACHE_MAX_SIZE: int = 1000
    
    # Rate Limiting
    RATE_LIMIT_REQUESTS: int = 100
    RATE_LIMIT_WINDOW: int = 60  # seconds
    
    # File Upload Configuration
    MAX_FILE_SIZE: int = 10 * 1024 * 1024  # 10MB
    UPLOAD_DIR: str = "uploads"
    
    # External API Configuration
    WEATHER_API_KEY: Optional[str] = None
    WEATHER_API_URL: str = "https://api.openweathermap.org/data/2.5"
    
    # Monitoring Configuration
    ENABLE_METRICS: bool = True
    METRICS_PORT: int = 9090
    HEALTH_CHECK_INTERVAL: int = 30  # seconds
    
    class Config:
        env_file = ".env"
        case_sensitive = False


# Create settings instance
settings = Settings()


# Database URL construction
def get_database_url() -> str:
    """Construct database URL from components"""
    if settings.DATABASE_URL:
        return settings.DATABASE_URL
    
    return f"postgresql://{settings.DATABASE_USER}:{settings.DATABASE_PASSWORD}@{settings.DATABASE_HOST}:{settings.DATABASE_PORT}/{settings.DATABASE_NAME}"


# Redis URL construction
def get_redis_url() -> str:
    """Construct Redis URL from components"""
    return f"redis://{settings.REDIS_HOST}:{settings.REDIS_PORT}/{settings.REDIS_DB}"


# Logging configuration
def setup_logging():
    """Setup logging configuration"""
    import logging
    import os
    
    # Create logs directory
    os.makedirs(os.path.dirname(settings.LOG_FILE), exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, settings.LOG_LEVEL.upper()),
        format=settings.LOG_FORMAT,
        handlers=[
            logging.FileHandler(settings.LOG_FILE),
            logging.StreamHandler()
        ]
    )


# CORS configuration
def get_cors_config():
    """Get CORS configuration"""
    return {
        "allow_origins": settings.ALLOWED_ORIGINS,
        "allow_credentials": True,
        "allow_methods": ["*"],
        "allow_headers": ["*"],
    }


# ML Model configuration
def get_model_config():
    """Get ML model configuration"""
    return {
        "model_path": settings.MODEL_PATH,
        "violation_model_file": settings.VIOLATION_MODEL_FILE,
        "full_model_path": os.path.join(settings.MODEL_PATH, settings.VIOLATION_MODEL_FILE)
    }


# Heatmap configuration
def get_heatmap_config():
    """Get heatmap configuration"""
    return {
        "grid_size": settings.HEATMAP_GRID_SIZE,
        "interpolation_method": settings.HEATMAP_INTERPOLATION,
        "color_scheme": settings.HEATMAP_COLOR_SCHEME,
        "opacity": settings.HEATMAP_OPACITY
    }


# Signal optimization configuration
def get_optimization_config():
    """Get signal optimization configuration"""
    return {
        "default_episodes": settings.OPTIMIZATION_EPISODES,
        "timeout": settings.OPTIMIZATION_TIMEOUT,
        "max_concurrent": settings.MAX_CONCURRENT_OPTIMIZATIONS
    }
