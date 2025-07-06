"""
Configuration settings for the Battery Literature GraphRAG Pipeline.
"""

from pydantic_settings import BaseSettings
from typing import Optional

class Settings(BaseSettings):
    """Application settings."""
    
    # Database settings
    DATABASE_URL: str = "postgresql://postgres:postgres@localhost:5432/battery_literature"
    
    # Graph database settings
    NEO4J_URI: str = "bolt://localhost:7687"
    NEO4J_USER: str = "neo4j"
    NEO4J_PASSWORD: str = "password"
    
    # Vector database settings
    WEAVIATE_URL: str = "http://localhost:8080"
    
    # GROBID settings
    GROBID_URL: str = "http://localhost:8070"
    
    # AWS settings
    AWS_ACCESS_KEY_ID: Optional[str] = None
    AWS_SECRET_ACCESS_KEY: Optional[str] = None
    S3_BUCKET: str = "battery-papers"
    
    # OpenAI settings
    OPENAI_API_KEY: Optional[str] = None
    
    class Config:
        env_file = ".env"

settings = Settings() 