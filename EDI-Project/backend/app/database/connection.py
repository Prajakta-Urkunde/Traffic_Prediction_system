from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
import asyncio
from typing import AsyncGenerator
import logging

from app.utils.config import settings

logger = logging.getLogger(__name__)

# Create SQLAlchemy engine with error handling
try:
    engine = create_engine(
        settings.DATABASE_URL,
        poolclass=StaticPool,
        connect_args={"check_same_thread": False} if "sqlite" in settings.DATABASE_URL else {},
        echo=settings.DEBUG
    )
except Exception as e:
    logger.warning(f"Failed to create database engine: {e}")
    engine = None

# Create SessionLocal class
try:
    SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine) if engine else None
except Exception as e:
    logger.warning(f"Failed to create session maker: {e}")
    SessionLocal = None

# Create Base class for models
Base = declarative_base()


async def init_db():
    """Initialize database tables"""
    if engine is None:
        logger.warning("Database engine not initialized, skipping database setup")
        return
    
    # Import all models here to ensure they're registered
    try:
        from app.database.models import TrafficData, TrafficViolation, TrafficSignal, PredictionLog
    except Exception as e:
        logger.warning(f"Failed to import models: {e}")
        return
    
    # Create tables
    Base.metadata.create_all(bind=engine)


def get_db():
    """Dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


async def get_async_db() -> AsyncGenerator:
    """Async dependency to get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
