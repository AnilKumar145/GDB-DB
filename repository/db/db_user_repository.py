"""Database-backed User Repository implementation.

Implements IUserRepository using PostgreSQL with explicit SQL queries.
Converts database rows to domain models and vice versa.
"""

from typing import Optional, List
from datetime import datetime
from domain.models import User
from repository.interfaces import IUserRepository
from gdb_logging.logger import LoggerProtocol
from .db_session import DatabaseSession
import logging

logger = logging.getLogger(__name__)


class DatabaseUserRepository(IUserRepository):
    """PostgreSQL-backed user repository.

    Responsibilities:
    - Persist/retrieve users from database
    - Convert database rows ↔ domain models
    - Handle SQL queries only (no business logic)
    - Raise domain exceptions
    """

    def __init__(self, db_session: DatabaseSession, logger_: LoggerProtocol):
        """Initialize database user repository.

        Args:
            db_session: DatabaseSession for database access
            logger_: Logger for audit trails
        """
        self._db = db_session
        self._logger = logger_

    def add(self, user: User) -> None:
        """Add new user to database.

        Args:
            user: User domain object
        """
        try:
            with self._db.transaction() as cursor:
                cursor.execute(
                    """
                    INSERT INTO users (
                        username, full_name, password, is_active
                    ) VALUES (%s, %s, %s, %s)
                    RETURNING id, created_at
                    """,
                    (
                        user.username,
                        user.full_name,
                        user.password,
                        user.is_active,
                    ),
                )
                result = cursor.fetchone()
                if result:
                    self._logger.info(
                        f"User created in database: username={user.username} "
                        f"full_name={user.full_name}"
                    )
        except Exception as e:
            self._logger.error(f"Error creating user {user.username}: {e}")
            raise

    def get(self, username: str) -> Optional[User]:
        """Get user by username.

        Args:
            username: Username to retrieve

        Returns:
            User domain object or None if not found
        """
        try:
            with self._db.read_only() as cursor:
                cursor.execute(
                    """
                    SELECT * FROM users WHERE username = %s
                    """,
                    (username,),
                )
                row = cursor.fetchone()
                if not row:
                    return None
                return self._row_to_user(row)
        except Exception as e:
            self._logger.error(f"Error retrieving user {username}: {e}")
            return None

    def update(self, user: User) -> None:
        """Update existing user.

        Args:
            user: User domain object with updated values

        Raises:
            KeyError: if user not found
        """
        try:
            with self._db.transaction() as cursor:
                cursor.execute(
                    """
                    UPDATE users SET
                        full_name = %s,
                        password = %s,
                        is_active = %s,
                        updated_at = CURRENT_TIMESTAMP
                    WHERE username = %s
                    """,
                    (
                        user.full_name,
                        user.password,
                        user.is_active,
                        user.username,
                    ),
                )
                if cursor.rowcount == 0:
                    raise KeyError(f"User '{user.username}' not found")
                self._logger.info(f"User updated: {user.username}")
        except KeyError:
            raise
        except Exception as e:
            self._logger.error(f"Error updating user {user.username}: {e}")
            raise KeyError(f"Failed to update user: {e}")

    def list_all(self) -> List[User]:
        """List all users.

        Returns:
            List of all User objects
        """
        try:
            with self._db.read_only() as cursor:
                cursor.execute(
                    """
                    SELECT * FROM users ORDER BY created_at
                    """
                )
                rows = cursor.fetchall()
                return [self._row_to_user(row) for row in rows]
        except Exception as e:
            self._logger.error(f"Error listing all users: {e}")
            return []

    @staticmethod
    def _row_to_user(row: dict) -> User:
        """Convert database row to domain model.

        Args:
            row: Database row (as dict from RealDictCursor)

        Returns:
            User domain object
        """
        return User(
            username=row['username'],
            full_name=row['full_name'],
            password=row['password'] or "",
            created_at=row['created_at'],
            is_active=row['is_active'],
        )
