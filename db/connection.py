"""
Database connection module for Didnegar application.
Provides a SQLAlchemy engine factory with proper error handling.
"""

import logging
import os
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

# Configure logging
logging.basicConfig(level=logging.ERROR)
logger = logging.getLogger(__name__)


def get_engine():
    """
    Create and return a SQLAlchemy engine with connection pooling and error handling.

    Returns:
        Engine: SQLAlchemy engine instance

    Raises:
        SQLAlchemyError: If database connection fails
    """

    db_uri = f"mysql+pymysql://{os.getenv('DB_USER')}:{os.getenv('DB_PASS')}@{os.getenv('DB_HOST')}/didnegar"

    try:
        return create_engine(
            db_uri,
            pool_pre_ping=True,
            connect_args={"charset": "utf8mb4"},
            echo=False,  # Set to True for debug mode in development
        )
    except SQLAlchemyError as e:
        logger.error("Database connection failed: %s", e)
        raise
