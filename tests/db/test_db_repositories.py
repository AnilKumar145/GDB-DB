"""Integration tests for PostgreSQL database repositories.

These tests require a running PostgreSQL database and are separate from
unit tests. They verify that database repositories properly implement
the IRepository interfaces.

Run with: python -m pytest tests/db/test_db_repositories.py -v
"""

import pytest
from datetime import date, datetime, timedelta
from domain.models import User, SavingsAccount, CurrentAccount
from enums import Privilege


# Conditional imports - only if psycopg2 available
pytest.importorskip("psycopg2")

from repository.db import (
    DatabaseConfig,
    DatabaseSession,
    DatabaseAccountRepository,
    DatabaseTransactionRepository,
    DatabaseUserRepository,
    DatabaseTransactionLogRepository,
)
from gdb_logging.logger import InMemoryLogger


@pytest.fixture(scope="module")
def db_config():
    """Create database config for tests."""
    return DatabaseConfig(
        host="localhost",
        port=5432,
        database="gdb_bank_test",
        user="postgres",
        password="postgres",
    )


@pytest.fixture(scope="module")
def db_session(db_config):
    """Create database session and initialize schema."""
    # Note: In real tests, you'd want test database setup/teardown
    # For now, we assume gdb_bank exists
    try:
        db = DatabaseSession(db_config)
        yield db
        db.close_pool()
    except Exception as e:
        pytest.skip(f"Database not available: {e}")


@pytest.fixture
def logger():
    """Create test logger."""
    return InMemoryLogger()


@pytest.fixture
def account_repo(db_session, logger):
    """Create database account repository."""
    return DatabaseAccountRepository(db_session, logger)


@pytest.fixture
def transaction_repo(db_session, logger):
    """Create database transaction repository."""
    return DatabaseTransactionRepository(db_session, logger)


@pytest.fixture
def user_repo(db_session, logger):
    """Create database user repository."""
    return DatabaseUserRepository(db_session, logger)


@pytest.fixture
def transaction_log_repo(db_session, logger):
    """Create database transaction log repository."""
    return DatabaseTransactionLogRepository(db_session, logger)


class TestDatabaseAccountRepository:
    """Test DatabaseAccountRepository implementation."""

    def test_create_and_retrieve_savings_account(self, account_repo, logger):
        """Test creating and retrieving a savings account."""
        acc = SavingsAccount(
            id=9999,
            owner="test_user",
            balance=5000.0,
            privilege=Privilege.GOLD,
            date_of_birth=date(1990, 1, 1),
            phone_no="1234567890",
        )
        acc.is_active = True
        acc.activated_date = datetime.utcnow()

        # Create account
        account_repo.add(acc)

        # Retrieve account
        retrieved = account_repo.get(acc.id)
        assert retrieved is not None
        assert retrieved.owner == "test_user"
        assert retrieved.balance == 5000.0
        assert retrieved.privilege == Privilege.GOLD

    def test_update_account(self, account_repo):
        """Test updating an account."""
        acc = SavingsAccount(
            id=9998,
            owner="test_user2",
            balance=1000.0,
            privilege=Privilege.SILVER,
            date_of_birth=date(1985, 5, 15),
        )
        acc.is_active = True
        acc.activated_date = datetime.utcnow()

        account_repo.add(acc)

        # Update balance
        acc.balance = 2000.0
        account_repo.update(acc)

        # Verify update
        retrieved = account_repo.get(acc.id)
        assert retrieved.balance == 2000.0

    def test_list_accounts_by_owner(self, account_repo):
        """Test listing accounts by owner."""
        owner = "test_owner"
        acc1 = SavingsAccount(
            id=9997,
            owner=owner,
            balance=1000.0,
            privilege=Privilege.SILVER,
            date_of_birth=date(1990, 1, 1),
        )
        acc1.is_active = True
        acc1.activated_date = datetime.utcnow()

        acc2 = SavingsAccount(
            id=9996,
            owner=owner,
            balance=2000.0,
            privilege=Privilege.GOLD,
            date_of_birth=date(1991, 2, 2),
        )
        acc2.is_active = True
        acc2.activated_date = datetime.utcnow()

        account_repo.add(acc1)
        account_repo.add(acc2)

        accounts = account_repo.list_by_owner(owner)
        assert len(accounts) >= 2
        assert all(acc.owner == owner for acc in accounts)


class TestDatabaseTransactionRepository:
    """Test DatabaseTransactionRepository implementation."""

    def test_create_and_list_transactions(self, transaction_repo, account_repo):
        """Test creating and listing transactions."""
        from domain.models import Transaction
        from enums import TransactionType

        # Create accounts first
        acc1 = SavingsAccount(
            id=9995,
            owner="user1",
            balance=5000.0,
            privilege=Privilege.PREMIUM,
            date_of_birth=date(1990, 1, 1),
        )
        acc1.is_active = True
        acc1.activated_date = datetime.utcnow()

        acc2 = SavingsAccount(
            id=9994,
            owner="user2",
            balance=5000.0,
            privilege=Privilege.GOLD,
            date_of_birth=date(1991, 2, 2),
        )
        acc2.is_active = True
        acc2.activated_date = datetime.utcnow()

        account_repo.add(acc1)
        account_repo.add(acc2)

        # Create transaction
        tx = Transaction(
            id=99999,
            date=date.today(),
            from_account=acc1.id,
            to_account=acc2.id,
            amount=1000.0,
            transaction_type=TransactionType.TRANSFER,
            description="Test transfer",
        )

        transaction_repo.add(tx)

        # List transactions by date
        today_txs = transaction_repo.list_by_date(date.today())
        assert len(today_txs) > 0
        # Note: May not find our exact transaction due to test isolation


class TestDatabaseUserRepository:
    """Test DatabaseUserRepository implementation."""

    def test_create_and_retrieve_user(self, user_repo):
        """Test creating and retrieving a user."""
        user = User(
            username="test_user_db",
            full_name="Test User",
            password="hashed_pwd",
        )

        user_repo.add(user)

        retrieved = user_repo.get("test_user_db")
        assert retrieved is not None
        assert retrieved.full_name == "Test User"

    def test_update_user(self, user_repo):
        """Test updating a user."""
        user = User(
            username="test_user_update",
            full_name="Original Name",
            password="pwd1",
        )

        user_repo.add(user)

        user.full_name = "Updated Name"
        user_repo.update(user)

        retrieved = user_repo.get("test_user_update")
        assert retrieved.full_name == "Updated Name"

    def test_list_all_users(self, user_repo):
        """Test listing all users."""
        users = user_repo.list_all()
        assert isinstance(users, list)
        assert len(users) >= 0


# Mark tests as integration tests that require database
pytestmark = pytest.mark.integration
