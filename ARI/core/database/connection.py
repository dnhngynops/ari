"""
Database connection and management module.
Provides centralized database connectivity for the ARI project.
"""

import sqlite3
import time
import logging
from contextlib import contextmanager
from typing import Optional

from core.config.settings import DATABASE_PATH, MAX_RETRIES

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Centralized database connection and management."""
    
    def __init__(self, db_path: str = DATABASE_PATH):
        self.db_path = db_path
        
    def create_connection(self, max_attempts: int = MAX_RETRIES, delay: int = 1) -> Optional[sqlite3.Connection]:
        """Create a database connection with retry logic."""
        attempt = 0
        while attempt < max_attempts:
            try:
                conn = sqlite3.connect(self.db_path, timeout=20)
                conn.execute("PRAGMA foreign_keys = ON")
                logger.debug(f"Database connection established: {self.db_path}")
                return conn
            except sqlite3.Error as e:
                logger.warning(f"Connection attempt {attempt + 1} failed: {e}")
                attempt += 1
                if attempt < max_attempts:
                    time.sleep(delay)
        
        logger.error(f"Failed to create database connection after {max_attempts} attempts")
        return None
    
    @contextmanager
    def get_connection(self):
        """Context manager for database connections."""
        conn = self.create_connection()
        if conn is None:
            raise ConnectionError("Could not establish database connection")
        
        try:
            yield conn
        except Exception as e:
            conn.rollback()
            logger.error(f"Database transaction failed: {e}")
            raise
        else:
            conn.commit()
        finally:
            conn.close()
    
    def execute_query(self, query: str, params: tuple = (), fetch: str = None):
        """Execute a query with automatic connection management."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(query, params)
            
            if fetch == 'one':
                return cursor.fetchone()
            elif fetch == 'all':
                return cursor.fetchall()
            elif fetch == 'many':
                return cursor.fetchmany()
            else:
                return cursor.lastrowid
    
    def execute_many(self, query: str, params_list: list):
        """Execute a query multiple times with different parameters."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.executemany(query, params_list)
            return cursor.rowcount


# Global database manager instance
db_manager = DatabaseManager()


# Convenience functions for backward compatibility
def create_connection(max_attempts: int = MAX_RETRIES, delay: int = 1) -> Optional[sqlite3.Connection]:
    """Legacy function - use db_manager.create_connection() instead."""
    return db_manager.create_connection(max_attempts, delay)


@contextmanager
def get_db_connection():
    """Context manager for database connections."""
    with db_manager.get_connection() as conn:
        yield conn 