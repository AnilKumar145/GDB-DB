"""Configuration module for GDB application.

Manages environment variables, database configuration, and runtime settings.
"""

import os
from enum import Enum
from typing import Optional

# Note: Deliberately NOT loading .env here due to logging module conflicts
# .env should be loaded in main.py before any other imports

class RepositoryType(Enum):
    """Repository implementation types."""
    IN_MEMORY = "in-memory"
    POSTGRESQL = "postgresql"


class Config:
    """Application configuration loaded from environment variables."""

    # Repository configuration
    REPOSITORY_TYPE: RepositoryType = RepositoryType(
        os.getenv("GDB_REPOSITORY", "in-memory")
    )

    # Database configuration (PostgreSQL)
    DB_HOST: str = os.getenv("DB_HOST", "localhost")
    DB_PORT: int = int(os.getenv("DB_PORT", "5432"))
    DB_NAME: str = os.getenv("DB_NAME", "F1GDB")
    DB_USER: str = os.getenv("DB_USER", "postgres")
    DB_PASSWORD: str = os.getenv("DB_PASSWORD", "anil")

    # Connection pool settings
    DB_MIN_CONNECTIONS: int = int(os.getenv("DB_MIN_CONNECTIONS", "2"))
    DB_MAX_CONNECTIONS: int = int(os.getenv("DB_MAX_CONNECTIONS", "10"))

    # Logging configuration
    LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")
    LOG_FILE: Optional[str] = os.getenv("LOG_FILE", "gdb.log")

    # Application settings
    DEBUG: bool = os.getenv("GDB_DEBUG", "false").lower() == "true"

    @classmethod
    def from_env(cls) -> 'Config':
        """Create config from environment variables."""
        return cls()

    @classmethod
    def set_repository(cls, repo_type: RepositoryType) -> None:
        """Set repository type at runtime."""
        cls.REPOSITORY_TYPE = repo_type

    @classmethod
    def to_dict(cls) -> dict:
        """Export configuration as dictionary."""
        return {
            "repository": cls.REPOSITORY_TYPE.value,
            "database": {
                "host": cls.DB_HOST,
                "port": cls.DB_PORT,
                "name": cls.DB_NAME,
                "user": cls.DB_USER,
            },
            "logging": {
                "level": cls.LOG_LEVEL,
                "file": cls.LOG_FILE,
            },
            "debug": cls.DEBUG,
        }
