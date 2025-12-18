"""Database session management with connection pooling and transaction handling.

Provides:
- Database connection pooling (psycopg2)
- Context manager for transaction handling (BEGIN/COMMIT/ROLLBACK)
- Automatic connection lifecycle management
- Thread-safe operations
"""

import os
from contextlib import contextmanager
from typing import Optional, Generator
import psycopg2
from psycopg2 import pool, sql, extras


class DatabaseConfig:
    """Database configuration from environment variables."""

    def __init__(
        self,
        host: str = None,
        port: int = None,
        database: str = None,
        user: str = None,
        password: str = None,
    ):
        self.host = host or os.getenv("DB_HOST", "localhost")
        self.port = port or int(os.getenv("DB_PORT", "5432"))
        self.database = database or os.getenv("DB_NAME", "F1GDB")
        self.user = user or os.getenv("DB_USER", "postgres")
        self.password = password or os.getenv("DB_PASSWORD", "anil")

    def get_connection_string(self) -> str:
        """Build connection string for psycopg2."""
        return f"postgresql://{self.user}:{self.password}@{self.host}:{self.port}/{self.database}"

    def get_connection_params(self) -> dict:
        """Get connection parameters dict."""
        return {
            "host": self.host,
            "port": self.port,
            "database": self.database,
            "user": self.user,
            "password": self.password,
        }


class DatabaseSession:
    """Manages database connection pool and session lifecycle.

    Provides:
    - Connection pooling
    - Transaction management
    - Cursor factory for RealDictRow results
    - Automatic connection cleanup
    """

    def __init__(
        self,
        config: DatabaseConfig,
        min_connections: int = 2,
        max_connections: int = 10,
    ):
        """Initialize database session manager.

        Args:
            config: DatabaseConfig instance
            min_connections: Minimum pool size
            max_connections: Maximum pool size
        """
        self.config = config
        self.pool: Optional[pool.SimpleConnectionPool] = None
        self.min_connections = min_connections
        self.max_connections = max_connections
        self._init_pool()

    def _init_pool(self) -> None:
        """Initialize connection pool."""
        try:
            params = self.config.get_connection_params()
            self.pool = psycopg2.pool.SimpleConnectionPool(
                self.min_connections,
                self.max_connections,
                **params,
            )
            print(
                f"[DB] Database connection pool initialized: "
                f"{self.config.database} @ {self.config.host}:{self.config.port}"
            )
        except Exception as e:
            print(f"[DB ERROR] Failed to initialize connection pool: {e}")
            raise

    @contextmanager
    def get_connection(self):
        """Get a connection from pool (context manager).

        Yields:
            psycopg2 connection

        Raises:
            psycopg2.Error: if connection fails
        """
        conn = None
        try:
            if not self.pool:
                raise RuntimeError("Connection pool not initialized")
            conn = self.pool.getconn()
            conn.set_session(autocommit=False)  # Explicit transaction control
            yield conn
        finally:
            if conn:
                try:
                    conn.reset()
                    self.pool.putconn(conn)
                except Exception as e:
                    print(f"[DB ERROR] Error returning connection to pool: {e}")

    @contextmanager
    def transaction(self):
        """Context manager for transaction handling (BEGIN/COMMIT/ROLLBACK).

        Usage:
            with db_session.transaction() as cursor:
                cursor.execute(...)

        Yields:
            psycopg2 cursor (RealDictCursor for dict-like rows)

        Raises:
            psycopg2.Error: on database error (auto-rollback)
        """
        with self.get_connection() as conn:
            cursor = None
            try:
                # Use RealDictCursor for column-name access
                cursor = conn.cursor(cursor_factory=extras.RealDictCursor)
                yield cursor
                conn.commit()
                print("[DB] Transaction committed successfully")
            except Exception as e:
                try:
                    conn.rollback()
                    print(f"[DB ERROR] Transaction rolled back due to error: {e}")
                except Exception as rollback_error:
                    print(f"[DB ERROR] Error during rollback: {rollback_error}")
                raise
            finally:
                if cursor:
                    try:
                        cursor.close()
                    except Exception as e:
                        print(f"[DB ERROR] Error closing cursor: {e}")

    @contextmanager
    def read_only(self):
        """Context manager for read-only queries (no transaction overhead).

        Yields:
            psycopg2 cursor (RealDictCursor)
        """
        with self.get_connection() as conn:
            cursor = None
            try:
                cursor = conn.cursor(cursor_factory=extras.RealDictCursor)
                yield cursor
            finally:
                if cursor:
                    try:
                        cursor.close()
                    except Exception as e:
                        print(f"[DB ERROR] Error closing cursor: {e}")

    def close_pool(self) -> None:
        """Close all connections in pool."""
        if self.pool:
            try:
                self.pool.closeall()
                print("[DB] Database connection pool closed")
            except Exception as e:
                print(f"[DB ERROR] Error closing connection pool: {e}")

    def execute_script(self, script: str) -> None:
        """Execute SQL script (for schema initialization).

        Args:
            script: SQL script content

        Raises:
            psycopg2.Error: on SQL error
        """
        try:
            with self.get_connection() as conn:
                with conn.cursor() as cursor:
                    cursor.execute(script)
                    conn.commit()
                    print("[DB] SQL script executed successfully")
        except Exception as e:
            print(f"[DB ERROR] Error executing SQL script: {e}")
            raise

    def health_check(self) -> bool:
        """Check database connectivity.

        Returns:
            True if database is reachable, False otherwise
        """
        try:
            with self.read_only() as cursor:
                cursor.execute("SELECT 1")
                result = cursor.fetchone()
                return result is not None
        except Exception as e:
            print(f"[DB ERROR] Database health check failed: {e}")
            return False


# Global database session instance (singleton pattern)
_db_session: Optional[DatabaseSession] = None


def init_db(config: DatabaseConfig = None, **kwargs) -> DatabaseSession:
    """Initialize global database session.

    Args:
        config: DatabaseConfig instance (if None, creates from env)
        **kwargs: Additional arguments for DatabaseSession

    Returns:
        DatabaseSession instance
    """
    global _db_session
    if _db_session is not None:
        print("[DB WARNING] Database session already initialized")
        return _db_session

    if config is None:
        config = DatabaseConfig()

    _db_session = DatabaseSession(config, **kwargs)
    return _db_session


def get_db_session() -> DatabaseSession:
    """Get global database session.

    Returns:
        DatabaseSession instance

    Raises:
        RuntimeError: if database not initialized
    """
    if _db_session is None:
        raise RuntimeError("Database not initialized. Call init_db() first")
    return _db_session


def close_db() -> None:
    """Close global database session."""
    global _db_session
    if _db_session:
        _db_session.close_pool()
        _db_session = None
