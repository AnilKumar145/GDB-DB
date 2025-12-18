"""Test suite for database repository layer.

These tests verify database repositories work correctly.
InMemory repositories are no longer used - we use PostgreSQL only.
"""

import pytest
from datetime import date
from domain.models import User, SavingsAccount, CurrentAccount, Transaction, TransactionLog
from enums import Privilege, TransactionType

# Note: Database repositories are tested in tests/db/test_db_repositories.py
# This file is kept for model structure validation


class TestUserModel:
    """Test User model structure."""
    
    def test_user_creation(self):
        """Test creating user."""
        user = User(username="alice", full_name="Alice Johnson")
        assert user.username == "alice"
        assert user.full_name == "Alice Johnson"
        assert user.is_active is True
    
    def test_user_with_password(self):
        """Test user with password."""
        user = User(username="bob", full_name="Bob Smith", password="secret123")
        assert user.password == "secret123"


class TestSavingsAccountModel:
    """Test SavingsAccount model structure."""
    
    def test_savings_account_creation(self):
        """Test creating savings account."""
        account = SavingsAccount(
            id=1000,
            owner="alice",
            balance=50000.00,
            date_of_birth=date(1990, 5, 15),
            pin="1234"
        )
        assert account.id == 1000
        assert account.owner == "alice"
        assert account.balance == 50000.00
        assert account.pin == "1234"
        assert account.privilege == Privilege.SILVER


class TestCurrentAccountModel:
    """Test CurrentAccount model structure."""
    
    def test_current_account_creation(self):
        """Test creating current account."""
        account = CurrentAccount(
            id=1001,
            owner="tech_corp",
            balance=100000.00,
            company_name="Tech Inc",
            registration_no="REG-001",
            pin="5678"
        )
        assert account.id == 1001
        assert account.company_name == "Tech Inc"
        assert account.registration_no == "REG-001"
        assert account.privilege == Privilege.SILVER


class TestTransactionModel:
    """Test Transaction model structure."""
    
    def test_transaction_creation(self):
        """Test creating transaction."""
        tx = Transaction(
            id=1,
            date=date(2024, 1, 1),
            from_account=1000,
            to_account=1001,
            amount=5000.00,
            transaction_type=TransactionType.TRANSFER,
            description="Transfer to Bob"
        )
        assert tx.id == 1
        assert tx.amount == 5000.00
        assert tx.transaction_type == TransactionType.TRANSFER
        assert tx.description == "Transfer to Bob"


class TestTransactionLogModel:
    """Test TransactionLog model structure."""
    
    def test_transaction_log_creation(self):
        """Test creating transaction log."""
        log = TransactionLog(
            id=1,
            transaction_id=100,
            account_id=1000,
            amount=5000.00,
            transaction_type=TransactionType.WITHDRAWAL,
            details="ATM withdrawal"
        )
        assert log.id == 1
        assert log.transaction_id == 100
        assert log.account_id == 1000
        assert log.amount == 5000.00
        assert log.transaction_type == TransactionType.WITHDRAWAL


class TestAccountDBId:
    """Test Account database ID tracking."""
    
    def test_account_db_id_field(self):
        """Test account has db_id field for database primary key."""
        account = SavingsAccount(
            id=1000,  # Account number (domain ID)
            owner="alice",
            balance=50000.00,
            date_of_birth=date(1990, 5, 15),
            db_id=1  # Database primary key
        )
        assert account.id == 1000
        assert account.db_id == 1

