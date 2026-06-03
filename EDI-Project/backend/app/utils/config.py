from pydantic_settings import BaseSettings
from typing import List
import os


class Settings(BaseSettings):
    # API Settings
    HOST: str = "0.0.0.0"
    PORT: int = 8000
    DEBUG: bool = True
    ALLOWED_HOSTS: List[str] = ["http://localhost:3000", "http://127.0.0.1:3000"]
    
    # Database Settings
    DATABASE_URL: str = "postgresql://traffic_user:traffic_pass@localhost:5432/traffic_db"
    
    # Redis Settings
    REDIS_URL: str = "redis://localhost:6379"
    
    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # ML Model Settings
    MODEL_PATH: str = "./models"
    PREDICTION_THRESHOLD: float = 0.7
    
    # External APIs
    WEATHER_API_KEY: str = ""
    MAP_API_KEY: str = ""
    
    class Config:
        env_file = ".env"


settings = Settings()
