from sqlalchemy import create_engine
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# Database URL from environment or default
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+asyncpg://app:app@localhost:5432/app")

# Database schema
DB_SCHEMA = os.getenv("DB_SCHEMA", "manager")

# Create SQLAlchemy engine with schema (asyncpg expects server_settings)
engine = create_async_engine(
    DATABASE_URL,
    connect_args={"server_settings": {"search_path": DB_SCHEMA}},
)

# Create AsyncSessionLocal class
AsyncSessionLocal = sessionmaker(
    engine, class_=AsyncSession, expire_on_commit=False
)

# Create Base class for models
Base = declarative_base()


async def get_db():
    """Dependency to get database session"""
    async with AsyncSessionLocal() as session:
        yield session
