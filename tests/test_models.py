"""Test suite for model validation."""

import pytest
from datetime import date
from domain.models.user import User
from domain.models.savings_account import SavingsAccount
from domain.models.current_account import CurrentAccount
from domain.models.transaction import Transaction
from domain.models.transaction_log import TransactionLog
from enums import Privilege, TransactionType


class TestUserModel:
    """Test User model."""
    
    def test_user_creation(self):
        """Test creating user."""
        user = User(username="alice", full_name="Alice Johnson")
        assert user.username == "alice"
        assert user.full_name == "Alice Johnson"
    
    def test_user_is_active_default(self):
        """Test user is active by default."""
        user = User(username="bob", full_name="Bob Smith")
        assert user.is_active is True
    
    def test_user_with_password(self):
        """Test user with password."""
        user = User(username="charlie", full_name="Charlie Brown", password="secure")
        assert user.password == "secure"


class TestSavingsAccountModel:
    """Test SavingsAccount model."""
    
    def test_savings_account_creation(self):
        """Test creating savings account."""
        acc = SavingsAccount(
            id=1000,
            owner="alice",
            balance=50000.00,
            date_of_birth=date(1990, 5, 15)
        )
        assert acc.id == 1000
        assert acc.owner == "alice"
        assert acc.balance == 50000.00
    
    def test_savings_account_privilege_default(self):
        """Test savings account privilege defaults to SILVER."""
        acc = SavingsAccount(
            id=1001,
            owner="bob",
            balance=30000.00,
            date_of_birth=date(1985, 3, 10)
        )
        assert acc.privilege == Privilege.SILVER


class TestCurrentAccountModel:
    """Test CurrentAccount model."""
    
    def test_current_account_creation(self):
        """Test creating current account."""
        acc = CurrentAccount(
            id=1002,
            owner="corp",
            balance=100000.00,
            company_name="Tech Inc",
            registration_no="REG-001"
        )
        assert acc.company_name == "Tech Inc"
        assert acc.registration_no == "REG-001"


class TestTransactionModel:
    """Test Transaction model."""
    
    def test_transaction_creation(self):
        """Test creating transaction."""
        tx = Transaction(
            id=1,
            date=date(2024, 1, 1),
            from_account=1000,
            to_account=None,
            amount=5000.00,
            transaction_type=TransactionType.DEPOSIT
        )
        assert tx.id == 1
        assert tx.amount == 5000.00
        assert tx.transaction_type == TransactionType.DEPOSIT


class TestTransactionLogModel:
    """Test TransactionLog model."""
    
    def test_transaction_log_creation(self):
        """Test creating transaction log."""
        log = TransactionLog(
            id=1,
            transaction_id=1,
            account_id=1000,
            amount=5000.00,
            transaction_type=TransactionType.DEPOSIT
        )
        assert log.id == 1
        assert log.amount == 5000.00
        assert log.transaction_type == TransactionType.DEPOSIT


class TestPrivilegeEnum:
    """Test Privilege enum."""
    
    def test_privilege_silver(self):
        """Test SILVER privilege."""
        assert hasattr(Privilege, 'SILVER')
    
    def test_privilege_gold(self):
        """Test GOLD privilege."""
        assert hasattr(Privilege, 'GOLD')
    
    def test_privilege_premium(self):
        """Test PREMIUM privilege."""
        assert hasattr(Privilege, 'PREMIUM')


class TestTransactionTypeEnum:
    """Test TransactionType enum."""
    
    def test_transaction_type_deposit(self):
        """Test DEPOSIT type."""
        assert hasattr(TransactionType, 'DEPOSIT')
    
    def test_transaction_type_withdrawal(self):
        """Test WITHDRAWAL type."""
        assert hasattr(TransactionType, 'WITHDRAWAL')
    
    def test_transaction_type_transfer(self):
        """Test TRANSFER type."""
        assert hasattr(TransactionType, 'TRANSFER')
