"""ML dependencies for dependency injection"""

from typing import Generator
from sqlalchemy.orm import Session
from backend.database.connection import get_db
from backend.ml.model_registry import ModelRegistry

def get_model_registry() -> Generator[ModelRegistry, None, None]:
    """Get model registry instance"""
    registry = ModelRegistry()
    try:
        yield registry
    finally:
        # Cleanup if needed
        pass
