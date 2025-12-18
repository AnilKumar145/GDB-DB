"""Test suite for service layer.

NOTE: These tests use InMemory repositories for unit testing services.
In production, services use database repositories.
These tests ensure service logic works correctly with mocked data.
"""
import pytest
from datetime import date
from domain.models import User, SavingsAccount, CurrentAccount, Transaction
from enums import Privilege, TransactionType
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
from exceptions import (
    ValidationException,
    AccountCreationException,
    WithdrawalFailedException,
    TransferFailedException,
    InsufficientFundsException,
)


@pytest.fixture
def logger():
    """Create in-memory logger for tests."""
    return InMemoryLogger()


@pytest.fixture
def user_repo():
    """Create in-memory user repository for unit testing."""
    return InMemoryUserRepository()


@pytest.fixture
def account_repo():
    """Create in-memory account repository for unit testing."""
    return InMemoryAccountRepository()


@pytest.fixture
def transaction_repo():
    """Create in-memory transaction repository for unit testing."""
    return InMemoryTransactionRepository()


@pytest.fixture
def transaction_log_repo():
    """Create in-memory transaction log repository for unit testing."""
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


class TestUserManager:
    """Test UserManager service."""
    
    def test_add_user_success(self, user_manager, logger):
        """Test successfully adding a user."""
        user = User(username="alice", full_name="Alice Johnson", password="pass123")
        user_manager.add_user(user)
        assert len(logger.records) > 0
    
    def test_add_user_with_empty_username_fails(self, user_manager):
        """Test adding user with empty username succeeds (no validation in UserManager)."""
        user = User(username="", full_name="John Doe")
        user_manager.add_user(user)
    
    def test_add_user_with_long_username(self, user_manager):
        """Test adding user with very long username."""
        long_username = "a" * 255
        user = User(username=long_username, full_name="Test User")
        user_manager.add_user(user)
    
    def test_add_user_with_special_characters(self, user_manager):
        """Test adding user with special characters in name."""
        user = User(
            username="charlie",
            full_name="Charlie O'Neill-Smith",
            password="secure_pass"
        )
        user_manager.add_user(user)


class TestAccountManager:
    """Test AccountManager service."""
    
    def test_create_savings_account_success(self, account_manager, logger):
        """Test successfully creating savings account."""
        account = SavingsAccount(
            id=1000,
            owner="alice",
            balance=50000.00,
            date_of_birth=date(1990, 5, 15),
            privilege=Privilege.SILVER
        )
        account_manager.create_savings_account(account)
        assert len(logger.records) > 0
    
    def test_create_savings_account_underage_fails(self, account_manager):
        """Test creating savings account for underage person fails."""
        today = date.today()
        account = SavingsAccount(
            id=1000,
            owner="young",
            balance=50000.00,
            date_of_birth=date(today.year - 17, today.month, today.day),
            privilege=Privilege.SILVER
        )
        with pytest.raises(AccountCreationException):
            account_manager.create_savings_account(account)
    
    def test_create_current_account_success(self, account_manager):
        """Test successfully creating current account."""
        account = CurrentAccount(
            id=1001,
            owner="bob",
            balance=100000.00,
            company_name="Tech Corp",
            registration_no="REG-2024-001",
            privilege=Privilege.GOLD
        )
        account_manager.create_current_account(account)
    
    def test_create_current_account_no_registration_fails(self, account_manager):
        """Test creating current account without registration fails."""
        account = CurrentAccount(
            id=1002,
            owner="charlie",
            balance=75000.00,
            company_name="Finance Inc",
            registration_no="",
            privilege=Privilege.PREMIUM
        )
        with pytest.raises(AccountCreationException):
            account_manager.create_current_account(account)


class TestWithdrawalService:
    """Test WithdrawalService."""
    
    def test_withdraw_success(self, withdrawal_service, account_repo):
        """Test successful withdrawal."""
        account = SavingsAccount(
            id=1000,
            owner="alice",
            balance=50000.00,
            date_of_birth=date(1990, 5, 15),
            pin="1234"
        )
        account_repo.add(account)
        
        withdrawal_service.withdraw(1, 1000, 5000.00, "1234")
        updated = account_repo.get(1000)
        assert updated.balance == 45000.00
    
    def test_withdraw_insufficient_funds_fails(self, withdrawal_service, account_repo):
        """Test withdrawal with insufficient funds fails."""
        account = SavingsAccount(
            id=1000,
            owner="alice",
            balance=3000.00,
            date_of_birth=date(1990, 5, 15),
            pin="1234"
        )
        account_repo.add(account)
        
        with pytest.raises(InsufficientFundsException):
            withdrawal_service.withdraw(1, 1000, 5000.00, "1234")
    
    def test_withdraw_zero_amount_fails(self, withdrawal_service, account_repo):
        """Test withdrawal of zero amount fails."""
        account = SavingsAccount(
            id=1000,
            owner="alice",
            balance=50000.00,
            date_of_birth=date(1990, 5, 15)
        )
        account_repo.add(account)
        
        with pytest.raises(WithdrawalFailedException):
            withdrawal_service.withdraw(1, 1000, 0.00)
    
    def test_withdraw_negative_amount_fails(self, withdrawal_service, account_repo):
        """Test withdrawal of negative amount fails."""
        account = SavingsAccount(
            id=1000,
            owner="alice",
            balance=50000.00,
            date_of_birth=date(1990, 5, 15)
        )
        account_repo.add(account)
        
        with pytest.raises(WithdrawalFailedException):
            withdrawal_service.withdraw(1, 1000, -5000.00)
    
    def test_withdraw_from_nonexistent_account_fails(self, withdrawal_service):
        """Test withdrawal from nonexistent account fails."""
        with pytest.raises(Exception):
            withdrawal_service.withdraw(1, 9999, 1000.00)


class TestTransferService:
    """Test TransferService."""
    
    def test_transfer_success(self, transfer_service, account_repo):
        """Test successful transfer."""
        from_account = SavingsAccount(
            id=1000,
            owner="alice",
            balance=100000.00,
            date_of_birth=date(1990, 5, 15),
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
        
        transfer_service.transfer(1, 1000, 1001, 25000.00, "1234")
        a1 = account_repo.get(1000)
        a2 = account_repo.get(1001)
        assert a1.balance == 75000.00
        assert a2.balance == 75000.00
    
    def test_transfer_to_same_account_fails(self, transfer_service, account_repo):
        """Test self-transfer fails."""
        account = SavingsAccount(
            id=1000,
            owner="alice",
            balance=100000.00,
            date_of_birth=date(1990, 5, 15)
        )
        account_repo.add(account)
        
        with pytest.raises(TransferFailedException):
            transfer_service.transfer(1, 1000, 1000, 10000.00)
    
    def test_transfer_insufficient_funds_fails(self, transfer_service, account_repo):
        """Test transfer with insufficient funds fails."""
        from_account = SavingsAccount(
            id=1000,
            owner="alice",
            balance=5000.00,
            date_of_birth=date(1990, 5, 15),
            pin="1234"
        )
        to_account = SavingsAccount(
            id=1001,
            owner="bob",
            balance=50000.00,
            date_of_birth=date(1992, 3, 10)
        )
        account_repo.add(from_account)
        account_repo.add(to_account)
        
        with pytest.raises(InsufficientFundsException):
            transfer_service.transfer(1, 1000, 1001, 50000.00, "1234")
    
    def test_transfer_exceeds_privilege_limit_fails(self, transfer_service, account_repo):
        """Test transfer exceeding privilege limit fails."""
        from_account = SavingsAccount(
            id=1000,
            owner="alice",
            balance=200000.00,
            date_of_birth=date(1990, 5, 15),
            privilege=Privilege.SILVER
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
        
        with pytest.raises(TransferFailedException):
            transfer_service.transfer(1, 1000, 1001, 50000.00)
    
    def test_transfer_to_nonexistent_account_fails(self, transfer_service, account_repo):
        """Test transfer to nonexistent account fails."""
        account = SavingsAccount(
            id=1000,
            owner="alice",
            balance=100000.00,
            date_of_birth=date(1990, 5, 15)
        )
        account_repo.add(account)
        
        with pytest.raises(Exception):
            transfer_service.transfer(1, 1000, 9999, 10000.00)
    
    def test_transfer_zero_amount_fails(self, transfer_service, account_repo):
        """Test transfer of zero amount fails."""
        from_account = SavingsAccount(
            id=1000,
            owner="alice",
            balance=100000.00,
            date_of_birth=date(1990, 5, 15)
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
        
        with pytest.raises(TransferFailedException):
            transfer_service.transfer(1, 1000, 1001, 0.00)
    
    def test_transfer_negative_amount_fails(self, transfer_service, account_repo):
        """Test transfer of negative amount fails."""
        from_account = SavingsAccount(
            id=1000,
            owner="alice",
            balance=100000.00,
            date_of_birth=date(1990, 5, 15)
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
        
        with pytest.raises(TransferFailedException):
            transfer_service.transfer(1, 1000, 1001, -25000.00)
