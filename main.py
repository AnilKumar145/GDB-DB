#!/usr/bin/env python
"""GDB Banking Application - Main Entry Point

This application demonstrates the Global Digital Bank (GDB) system with:
- User management (create users)
- Account creation (savings and current accounts)
- Transactions (deposits, withdrawals, transfers)
- PostgreSQL persistence (or in-memory for testing)

Run this to store data in the database:
    python main.py

Data will be stored in F1GDB PostgreSQL database.
"""

# CRITICAL: Load .env FIRST, before any other imports
import sys
import os
from pathlib import Path

# Load environment variables from .env BEFORE importing anything else
env_path = Path(__file__).parent / ".env"
if env_path.exists():
    from dotenv import load_dotenv
    load_dotenv(str(env_path))

# Get stdlib logging before we add local path
import logging as stdlib_logging

# Add project root to path AFTER stdlib imports
sys.path.insert(0, str(Path(__file__).parent))

from config import Config, RepositoryType
from domain.models.user import User
from domain.models.account import Account
from domain.models.savings_account import SavingsAccount
from domain.models.current_account import CurrentAccount
from domain.models.transaction import Transaction
from enums import Privilege, TransactionType
from service.user_manager import UserManager
from service.account_manager import AccountManager
from service.deposit_service import DepositService
from service.withdrawal_service import WithdrawalService
from service.transfer_service import TransferService
from service.transaction_manager import TransactionManager


def initialize_repositories(logger):
    """Initialize database repositories (PostgreSQL only).
    
    Args:
        logger: Logger instance for repositories
    
    Returns:
        Tuple of (user_repo, account_repo, transaction_repo, transaction_log_repo)
    
    Raises:
        Exception: if database connection fails
    """
    print(f"[INFO] Using PostgreSQL: {Config.DB_NAME}@{Config.DB_HOST}:{Config.DB_PORT}")
    
    from repository.db.db_session import DatabaseSession, DatabaseConfig
    from repository.db.db_user_repository import DatabaseUserRepository
    from repository.db.db_account_repository import DatabaseAccountRepository
    from repository.db.db_transaction_repository import DatabaseTransactionRepository
    from repository.db.db_transaction_log_repository import DatabaseTransactionLogRepository
    
    try:
        db_config = DatabaseConfig(
            host=Config.DB_HOST,
            port=Config.DB_PORT,
            database=Config.DB_NAME,
            user=Config.DB_USER,
            password=Config.DB_PASSWORD,
        )
        db_session = DatabaseSession(
            config=db_config,
            min_connections=Config.DB_MIN_CONNECTIONS,
            max_connections=Config.DB_MAX_CONNECTIONS,
        )
        
        user_repo = DatabaseUserRepository(db_session, logger)
        account_repo = DatabaseAccountRepository(db_session, logger)
        transaction_repo = DatabaseTransactionRepository(db_session, logger)
        transaction_log_repo = DatabaseTransactionLogRepository(db_session, logger)
        
        print("[DB] Database connection pool initialized: F1GDB @ localhost:5432")
        print("[OK] Connected to PostgreSQL - Data will be stored in F1GDB")
        return user_repo, account_repo, transaction_repo, transaction_log_repo
        
    except Exception as e:
        print(f"[ERROR] Failed to connect to PostgreSQL: {e}")
        raise


class ConsoleLogger:
    """Simple console logger for application logging."""
    
    def info(self, msg: str) -> None:
        print(f"[INFO] {msg}")
    
    def error(self, msg: str) -> None:
        print(f"[ERROR] {msg}")
    
    def debug(self, msg: str) -> None:
        print(f"[DEBUG] {msg}")


def main():
    """Main application - creates users, accounts, and performs transactions."""
    
    print("\n" + "="*60)
    print("GDB Banking Application - Data Storage Demo")
    print("="*60)
    
    # Create logger
    logger = ConsoleLogger()
    
    # Initialize repositories
    user_repo, account_repo, transaction_repo, transaction_log_repo = initialize_repositories(logger)
    
    # Create service instances
    user_manager = UserManager(user_repo, logger)
    account_manager = AccountManager(account_repo, logger)
    deposit_service = DepositService(account_repo, transaction_repo, transaction_log_repo, logger)
    withdrawal_service = WithdrawalService(account_repo, transaction_repo, transaction_log_repo, logger)
    transfer_service = TransferService(account_repo, transaction_repo, logger)
    transaction_manager = TransactionManager(transaction_repo, logger)
    
    try:
        # Create users
        print("\n[STEP 1] Creating users...")
        user_alice = User(username="alice", full_name="Alice Johnson", password="pass123")
        try:
            user_manager.add_user(user_alice)
            print(f"  [OK] User created: {user_alice.username} ({user_alice.full_name})")
        except Exception as e:
            print(f"  [INFO] User already exists, skipping: {user_alice.username}")
        
        user_bob = User(username="bob", full_name="Bob Smith", password="pass456")
        try:
            user_manager.add_user(user_bob)
            print(f"  [OK] User created: {user_bob.username} ({user_bob.full_name})")
        except Exception as e:
            print(f"  [INFO] User already exists, skipping: {user_bob.username}")
        
        user_charlie = User(username="charlie", full_name="Charlie Brown", password="pass789")
        try:
            user_manager.add_user(user_charlie)
            print(f"  [OK] User created: {user_charlie.username} ({user_charlie.full_name})")
        except Exception as e:
            print(f"  [INFO] User already exists, skipping: {user_charlie.username}")
        
        # Create accounts
        print("\n[STEP 2] Creating accounts...")
        
        from datetime import date
        
        # Create or retrieve accounts
        alice_savings = SavingsAccount(
            id=0,  # Will be auto-generated by sequence
            owner="alice",
            balance=200000.00,
            privilege=Privilege.PREMIUM,
            currency="USD",
            pin="1234",  # PIN for Alice's account
            date_of_birth=date(1990, 5, 15),
            gender="Female",
            phone_no="555-0001",
        )
        try:
            account_manager.create_savings_account(alice_savings)
            print(f"  [OK] Savings Account created: #{alice_savings.id}")
        except Exception as e:
            print(f"  [INFO] Account already exists, retrieving...")
            # Find existing account by owner
            existing_accounts = account_repo.list_by_owner("alice")
            if existing_accounts:
                # Get the existing account and update its PIN
                existing_account = existing_accounts[0]
                existing_account.pin = "1234"  # Set the PIN
                account_repo.update(existing_account)  # Update in database
                alice_savings = existing_account
                print(f"  [OK] Account retrieved: #{alice_savings.id} (PIN updated)")
        
        bob_current = CurrentAccount(
            id=0,  # Will be auto-generated by sequence
            owner="bob",
            balance=100000.00,
            privilege=Privilege.GOLD,
            currency="USD",
            pin="5678",  # PIN for Bob's account
            company_name="Tech Corp",
            website="www.techcorp.com",
            registration_no="REG-2024-001",
        )
        try:
            account_manager.create_current_account(bob_current)
            print(f"  [OK] Current Account created: #{bob_current.id}")
        except Exception as e:
            print(f"  [INFO] Account already exists, retrieving...")
            # Find existing account by owner
            existing_accounts = account_repo.list_by_owner("bob")
            if existing_accounts:
                # Get the existing account and update its PIN
                existing_account = existing_accounts[0]
                existing_account.pin = "5678"  # Set the PIN
                account_repo.update(existing_account)  # Update in database
                bob_current = existing_account
                print(f"  [OK] Account retrieved: #{bob_current.id} (PIN updated)")
        
        charlie_savings = SavingsAccount(
            id=0,  # Will be auto-generated by sequence
            owner="charlie",
            balance=50000.00,
            privilege=Privilege.SILVER,
            currency="USD",
            pin="9012",  # PIN for Charlie's account
            date_of_birth=date(1985, 12, 25),
            gender="Male",
            phone_no="555-0003",
        )
        try:
            account_manager.create_savings_account(charlie_savings)
            print(f"  [OK] Savings Account created: #{charlie_savings.id}")
        except Exception as e:
            print(f"  [INFO] Account already exists, retrieving...")
            # Find existing account by owner
            existing_accounts = account_repo.list_by_owner("charlie")
            if existing_accounts:
                # Get the existing account and update its PIN
                existing_account = existing_accounts[0]
                existing_account.pin = "9012"  # Set the PIN
                account_repo.update(existing_account)  # Update in database
                charlie_savings = existing_account
                print(f"  [OK] Account retrieved: #{charlie_savings.id} (PIN updated)")
        
        # Perform transactions
        print("\n[STEP 3] Performing transactions with PIN validation...")
        
        try:
            # Withdrawal with PIN verification
            tx1 = withdrawal_service.withdraw(
                tx_id=5000,
                account_id=alice_savings.id,
                amount=5000.00,
                pin="1234"  # Alice's PIN
            )
            print(f"  [OK] Withdrawal (PIN verified): Account {alice_savings.id} - $5,000.00")
        except Exception as e:
            print(f"  [ERROR] Withdrawal failed: {e}")
        
        try:
            # Deposit with PIN verification
            tx2 = deposit_service.deposit(
                tx_id=5001,
                account_id=bob_current.id,
                amount=10000.00,
                pin="5678"  # Bob's PIN
            )
            print(f"  [OK] Deposit (PIN verified): Account {bob_current.id} + $10,000.00")
        except Exception as e:
            print(f"  [ERROR] Deposit failed: {e}")
        
        try:
            # Transfer with PIN verification
            tx3 = transfer_service.transfer(
                tx_id=5002,
                from_account_id=alice_savings.id,
                to_account_id=bob_current.id,
                amount=50000.00,
                pin="1234"  # Alice's PIN (source account PIN)
            )
            print(f"  [OK] Transfer (PIN verified): {alice_savings.id} -> {bob_current.id} | $50,000.00")
        except Exception as e:
            print(f"  [ERROR] Transfer failed: {e}")
        
        # Display final balances
        print("\n[STEP 4] Final Account Balances:")
        print(f"  Alice ({alice_savings.id}): ${alice_savings.balance:,.2f}")
        print(f"  Bob ({bob_current.id}): ${bob_current.balance:,.2f}")
        print(f"  Charlie ({charlie_savings.id}): ${charlie_savings.balance:,.2f}")
        
        print("\n" + "="*60)
        print("SUCCESS: All data has been stored in the database!")
        print("="*60 + "\n")
        
        return 0
        
    except Exception as e:
        print(f"\n[ERROR] Application failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
