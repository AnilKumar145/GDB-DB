"""User management service."""

from typing import Optional
from domain.models import User
from repository.interfaces import IUserRepository
from gdb_logging.logger import LoggerProtocol
from exceptions import UserManagementException


class UserManager:
    """Manages user lifecycle: create, edit, view, deactivate."""

    def __init__(self, user_repo: IUserRepository, logger: LoggerProtocol) -> None:
        self._repo = user_repo
        self._logger = logger

    def add_user(self, user: User) -> None:
        """Add a new user.

        Args:
            user: User object

        Raises:
            UserManagementException: if user already exists or invalid
        """
        if self._repo.get(user.username):
            raise UserManagementException(f"User '{user.username}' already exists")

        self._repo.add(user)
        self._logger.info(f"User created: {user.username} ({user.full_name})")

    def get_user(self, username: str) -> User:
        """Get user by username.

        Args:
            username: Username

        Returns:
            User object

        Raises:
            UserManagementException: if user not found
        """
        user = self._repo.get(username)
        if not user:
            raise UserManagementException(f"User '{username}' not found")
        return user

    def edit_user(self, username: str, full_name: Optional[str] = None, password: Optional[str] = None) -> None:
        """Edit user information.

        Args:
            username: Username to edit
            full_name: New full name (optional)
            password: New password (optional)

        Raises:
            UserManagementException: if user not found
        """
        user = self._repo.get(username)
        if not user:
            raise UserManagementException(f"User '{username}' not found")

        if full_name:
            user.full_name = full_name
        if password:
            user.password = password  # In production: hash the password

        self._repo.update(user)
        self._logger.info(f"User updated: {username}")

    def deactivate_user(self, username: str) -> None:
        """Deactivate a user.

        Args:
            username: Username to deactivate

        Raises:
            UserManagementException: if user not found
        """
        user = self._repo.get(username)
        if not user:
            raise UserManagementException(f"User '{username}' not found")

        user.is_active = False
        self._repo.update(user)
        self._logger.info(f"User deactivated: {username}")

    def list_all_users(self):
        """List all users."""
        return self._repo.list_all()
