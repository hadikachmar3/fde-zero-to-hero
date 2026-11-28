"""Run application tasks: load settings, read data, and return response models."""

# Python logging reports a failed connection without exposing credentials.
import logging

# Installed packages: Psycopg reports database failures; Pydantic reports invalid settings.
import psycopg
from pydantic import ValidationError

# Local modules provide settings, database reads, and the API response models.
from app.config import get_settings
from app.db import check_database

logger = logging.getLogger(__name__)


def can_query_database() -> bool:
    """Return whether PostgreSQL accepts our connection and SELECT 1 query."""
    try:
        check_database(get_settings())
    except (psycopg.Error, ValidationError):
        # Keep connection details out of HTTP responses and logs.
        logger.warning("Database connection check failed")
        return False
    return True
