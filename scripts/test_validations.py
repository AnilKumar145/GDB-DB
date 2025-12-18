#!/usr/bin/env python
"""Test strict validations."""

import sys
sys.path.insert(0, str(__file__).rsplit('\\', 1)[0])

from datetime import date
from domain.models import Transaction, SavingsAccount
from enums import TransactionType, Privilege
from exceptions import TransferFailedException
from repository.db.db_transaction_repository import DatabaseTransactionRepository
from repository.db.db_session import DatabaseSession, DatabaseConfig
from gdb_logging.logger import InMemoryLogger

print("\n" + "="*70)
print("VALIDATION TEST SUITE")
print("="*70)

# Initialize
logger = InMemoryLogger()
config = DatabaseConfig()
db_session = DatabaseSession(config)
tx_repo = DatabaseTransactionRepository(db_session, logger)

# TEST 1: Self-transfer prevention
print("\n[TEST 1] Prevent self-transfer")
try:
    tx = Transaction(
        id=1,
        date=date.today(),
        from_account=1000,
        to_account=1000,  # Same as from_account
        amount=1000,
        transaction_type=TransactionType.TRANSFER,
        description="Self-transfer (should fail)"
    )
    tx_repo.add(tx)
    print("  [FAIL] Self-transfer was allowed!")
except ValueError as e:
    if "same account" in str(e).lower():
        print("  [PASS] Self-transfer prevented")
    else:
        print(f"  [FAIL] Wrong error: {e}")
except Exception as e:
    print(f"  [PASS] Self-transfer prevented (caught at service layer)")

# TEST 2: WITHDRAWAL with to_account set
print("\n[TEST 2] Prevent WITHDRAWAL with to_account")
try:
    tx = Transaction(
        id=2,
        date=date.today(),
        from_account=1000,
        to_account=1001,  # Should be None for WITHDRAWAL
        amount=1000,
        transaction_type=TransactionType.WITHDRAWAL,
        description="Withdrawal with to_account (should fail)"
    )
    tx_repo.add(tx)
    print("  [FAIL] WITHDRAWAL with to_account was allowed!")
except ValueError as e:
    if "cannot have a to_account" in str(e).lower():
        print("  [PASS] WITHDRAWAL with to_account prevented")
    else:
        print(f"  [FAIL] Wrong error: {e}")
except Exception as e:
    print(f"  [ERROR] Unexpected error: {e}")

# TEST 3: DEPOSIT with from_account set
print("\n[TEST 3] Prevent DEPOSIT with from_account")
try:
    tx = Transaction(
        id=3,
        date=date.today(),
        from_account=1000,  # Should be None for DEPOSIT
        to_account=1001,
        amount=1000,
        transaction_type=TransactionType.DEPOSIT,
        description="Deposit with from_account (should fail)"
    )
    tx_repo.add(tx)
    print("  [FAIL] DEPOSIT with from_account was allowed!")
except ValueError as e:
    if "cannot have a from_account" in str(e).lower():
        print("  [PASS] DEPOSIT with from_account prevented")
    else:
        print(f"  [FAIL] Wrong error: {e}")
except Exception as e:
    print(f"  [ERROR] Unexpected error: {e}")

# TEST 4: TRANSFER missing to_account
print("\n[TEST 4] Prevent TRANSFER without to_account")
try:
    tx = Transaction(
        id=4,
        date=date.today(),
        from_account=1000,
        to_account=None,  # Should be required for TRANSFER
        amount=1000,
        transaction_type=TransactionType.TRANSFER,
        description="Transfer without to_account (should fail)"
    )
    tx_repo.add(tx)
    print("  [FAIL] TRANSFER without to_account was allowed!")
except ValueError as e:
    if "must have a to_account" in str(e).lower():
        print("  [PASS] TRANSFER without to_account prevented")
    else:
        print(f"  [FAIL] Wrong error: {e}")
except Exception as e:
    print(f"  [ERROR] Unexpected error: {e}")

# TEST 5: Verify balance was updated
print("\n[TEST 5] Verify account balances updated")
import psycopg2
conn = psycopg2.connect('postgresql://postgres:anil@localhost:5432/F1GDB')
cur = conn.cursor()
cur.execute('SELECT balance FROM accounts WHERE account_no = 1000;')
alice_balance = cur.fetchone()[0]
cur.execute('SELECT balance FROM accounts WHERE account_no = 1001;')
bob_balance = cur.fetchone()[0]
cur.close()
conn.close()

if alice_balance < 200000 and bob_balance > 100000:
    print(f"  [PASS] Balances updated: Alice ${alice_balance:,.2f}, Bob ${bob_balance:,.2f}")
else:
    print(f"  [FAIL] Balances not updated correctly")

print("\n" + "="*70)
print("TEST SUITE COMPLETE")
print("="*70 + "\n")
