"""Comprehensive integration tests for GDB banking application.

NOTE: These tests use InMemory repositories for fast integration testing.
In production, the application uses PostgreSQL database repositories.
These tests validate the complete workflow with mocked data.
"""

import pytest
from datetime import date
from domain.models.user import User
from domain.models.savings_account import SavingsAccount
from domain.models.current_account import CurrentAccount
from enums import Privilege
from service.user_manager import UserManager
from service.account_manager import AccountManager
from service.withdrawal_service import WithdrawalService
from service.deposit_service import DepositService
from service.transfer_service import TransferService
from repository.in_memory import (
    InMemoryUserRepository,
    InMemoryAccountRepository,
    InMemoryTransactionRepository,
    InMemoryTransactionLogRepository,
)
from gdb_logging.logger import InMemoryLogger


@pytest.fixture
def logger():
    """Create in-memory logger for testing."""
    return InMemoryLogger()


@pytest.fixture
def user_repo():
    """Create user repository."""
    return InMemoryUserRepository()


@pytest.fixture
def account_repo():
    """Create account repository."""
    return InMemoryAccountRepository()


@pytest.fixture
def transaction_repo():
    """Create transaction repository."""
    return InMemoryTransactionRepository()


@pytest.fixture
def transaction_log_repo():
    """Create transaction log repository."""
    return InMemoryTransactionLogRepository()


@pytest.fixture
def user_manager(user_repo, logger):
    """Create user manager."""
    return UserManager(user_repo, logger)


@pytest.fixture
def account_manager(account_repo, logger):
    """Create account manager."""
    return AccountManager(account_repo, logger)


@pytest.fixture
def withdrawal_service(account_repo, transaction_repo, transaction_log_repo, logger):
    """Create withdrawal service."""
    return WithdrawalService(account_repo, transaction_repo, transaction_log_repo, logger)


@pytest.fixture
def deposit_service(account_repo, transaction_repo, transaction_log_repo, logger):
    """Create deposit service."""
    return DepositService(account_repo, transaction_repo, transaction_log_repo, logger)


@pytest.fixture
def transfer_service(account_repo, transaction_repo, logger):
    """Create transfer service."""
    return TransferService(account_repo, transaction_repo, logger)


class TestAccountCreation:
    """Test comprehensive account creation workflows."""
    
    def test_create_savings_account_workflow(self, account_manager, account_repo):
        """Test complete savings account creation workflow."""
        account = SavingsAccount(
            id=1000,
            owner="alice",
            balance=50000.00,
            date_of_birth=date(1990, 5, 15),
            privilege=Privilege.SILVER
        )
        account_manager.create_savings_account(account)
        stored = account_repo.get(1000)
        assert stored.owner == "alice"
        assert stored.balance == 50000.00
    
    def test_create_current_account_workflow(self, account_manager, account_repo):
        """Test complete current account creation workflow."""
        account = CurrentAccount(
            id=1001,
            owner="bob",
            balance=100000.00,
            company_name="Tech Corp",
            registration_no="REG-2024-001",
            privilege=Privilege.GOLD
        )
        account_manager.create_current_account(account)
        stored = account_repo.get(1001)
        assert stored.owner == "bob"


class TestWithdrawalWorkflows:
    """Test comprehensive withdrawal workflows."""
    
    def test_withdrawal_success_updates_balance(self, withdrawal_service, account_repo):
        """Test successful withdrawal updates balance correctly."""
        account = SavingsAccount(
            id=1000,
            owner="alice",
            balance=50000.00,
            date_of_birth=date(1990, 5, 15),
            pin="1234"
        )
        account_repo.add(account)
        
        withdrawal_service.withdraw(1, 1000, 10000.00, "1234")
        updated = account_repo.get(1000)
        assert updated.balance == 40000.00


class TestTransferWorkflows:
    """Test comprehensive transfer workflows."""
    
    def test_transfer_success_between_accounts(self, transfer_service, account_repo):
        """Test successful transfer between different accounts."""
        from_account = SavingsAccount(
            id=1000,
            owner="alice",
            balance=100000.00,
            date_of_birth=date(1990, 5, 15),
            privilege=Privilege.GOLD,
            pin="1234"
        )
        to_account = CurrentAccount(
            id=1001,
            owner="bob",
            balance=50000.00,
            company_name="Tech Corp",
            registration_no="REG-2024-001"
        )
        account_repo.add(from_account)
        account_repo.add(to_account)
        
        transfer_service.transfer(1, 1000, 1001, 30000.00, "1234")
        
        updated_from = account_repo.get(1000)
        updated_to = account_repo.get(1001)
        assert updated_from.balance == 70000.00
        assert updated_to.balance == 80000.00


class TestUserManagement:
    """Test comprehensive user management workflows."""
    
    def test_add_and_retrieve_user(self, user_manager, user_repo):
        """Test adding and retrieving user."""
        user = User(
            username="alice",
            full_name="Alice Johnson",
            password="secure_pass"
        )
        user_manager.add_user(user)
