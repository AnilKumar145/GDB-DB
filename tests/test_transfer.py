"""Transfer service unit tests.

NOTE: These tests use InMemory repositories for fast unit testing.
In production, TransferService uses database repositories.
These tests validate transfer logic without database overhead.
"""

import pytest
from datetime import date
from domain.models.savings_account import SavingsAccount
from domain.models.current_account import CurrentAccount
from enums import Privilege
from service.transfer_service import TransferService
from repository.in_memory import InMemoryAccountRepository, InMemoryTransactionRepository
from gdb_logging.logger import InMemoryLogger
from exceptions import InsufficientFundsException


@pytest.fixture
def transfer_service():
    """Create transfer service with in-memory repositories for testing."""
    account_repo = InMemoryAccountRepository()
    transaction_repo = InMemoryTransactionRepository()
    logger = InMemoryLogger()
    return TransferService(account_repo, transaction_repo, logger)


@pytest.fixture
def account_repo():
    """Create in-memory account repository for testing."""
    return InMemoryAccountRepository()


def test_successful_transfer(transfer_service):
    """Test successful transfer between accounts."""
    account_repo = InMemoryAccountRepository()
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
    
    # Recreate transfer service with proper repo
    tx_repo = InMemoryTransactionRepository()
    logger = InMemoryLogger()
    ts = TransferService(account_repo, tx_repo, logger)
    
    ts.transfer(1, 1000, 1001, 25000.00, "1234")
    
    assert account_repo.get(1000).balance == 75000.00
    assert account_repo.get(1001).balance == 75000.00


def test_transfer_insufficient_funds(transfer_service):
    """Test transfer with insufficient funds fails."""
    account_repo = InMemoryAccountRepository()
    from_account = SavingsAccount(
        id=1000,
        owner="alice",
        balance=10000.00,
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
    
    # Recreate transfer service with proper repo
    tx_repo = InMemoryTransactionRepository()
    logger = InMemoryLogger()
    ts = TransferService(account_repo, tx_repo, logger)
    
    with pytest.raises(InsufficientFundsException):
        ts.transfer(1, 1000, 1001, 50000.00, "1234")


def test_transfer_daily_limit_exceeded(transfer_service):
    """Test transfer exceeding daily limit fails."""
    account_repo = InMemoryAccountRepository()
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
    
    # Recreate transfer service with proper repo
    tx_repo = InMemoryTransactionRepository()
    logger = InMemoryLogger()
    ts = TransferService(account_repo, tx_repo, logger)
    
    from exceptions import TransferFailedException
    with pytest.raises(TransferFailedException):
        ts.transfer(1, 1000, 1001, 50000.00)
