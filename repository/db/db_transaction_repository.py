"""Database-backed Transaction Repository implementation.

Implements ITransactionRepository using PostgreSQL with explicit SQL queries.
Converts database rows to domain models and vice versa.
"""

from typing import Optional, List
from datetime import date, datetime
from domain.models import Transaction
from repository.interfaces import ITransactionRepository
from gdb_logging.logger import LoggerProtocol
from .db_session import DatabaseSession
import logging

logger = logging.getLogger(__name__)


class DatabaseTransactionRepository(ITransactionRepository):
    """PostgreSQL-backed transaction repository.

    Responsibilities:
    - Persist/retrieve transactions from database
    - Date-based partitioning for query efficiency
    - Convert database rows ↔ domain models
    - Handle SQL queries only (no business logic)
    """

    def __init__(self, db_session: DatabaseSession, logger_: LoggerProtocol):
        """Initialize database transaction repository.

        Args:
            db_session: DatabaseSession for database access
            logger_: Logger for audit trails
        """
        self._db = db_session
        self._logger = logger_

    def add(self, transaction: Transaction) -> None:
        """Add new transaction to database.

        Args:
            transaction: Transaction domain object
        """
        try:
            # Validate transaction type vs account fields
            tx_type = transaction.transaction_type.value
            
            if tx_type == 'WITHDRAWAL':
                if transaction.to_account is not None:
                    raise ValueError("WITHDRAWAL transaction cannot have a to_account (destination)")
                if transaction.from_account is None:
                    raise ValueError("WITHDRAWAL transaction must have a from_account (source)")
            
            elif tx_type == 'DEPOSIT':
                if transaction.from_account is not None:
                    raise ValueError("DEPOSIT transaction cannot have a from_account (source)")
                if transaction.to_account is None:
                    raise ValueError("DEPOSIT transaction must have a to_account (destination)")
            
            elif tx_type == 'TRANSFER':
                if transaction.from_account is None:
                    raise ValueError("TRANSFER transaction must have a from_account (source)")
                if transaction.to_account is None:
                    raise ValueError("TRANSFER transaction must have a to_account (destination)")
                if transaction.from_account == transaction.to_account:
                    raise ValueError("Cannot transfer to the same account")
            
            with self._db.transaction() as cursor:
                # Insert main transaction
                cursor.execute(
                    """
                    INSERT INTO transactions (
                        transaction_date, from_account, to_account, amount,
                        transaction_type, description, status
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        transaction.date,
                        transaction.from_account,
                        transaction.to_account,
                        transaction.amount,
                        transaction.transaction_type.value,
                        transaction.description,
                        'COMPLETED',
                    ),
                )
                result = cursor.fetchone()
                if result:
                    transaction.id = result['id']
                    
                    # Create transaction logs for audit trail
                    # For WITHDRAWAL: log from_account
                    # For DEPOSIT: log to_account
                    # For TRANSFER: log both accounts
                    tx_type = transaction.transaction_type.value
                    
                    if tx_type == 'WITHDRAWAL' and transaction.from_account:
                        cursor.execute(
                            """
                            INSERT INTO transaction_logs (
                                transaction_id, account_id, amount, transaction_type, details
                            ) VALUES (%s, %s, %s, %s, %s)
                            """,
                            (
                                transaction.id,
                                transaction.from_account,
                                transaction.amount,
                                tx_type,
                                f"Withdrawal from account {transaction.from_account}",
                            ),
                        )
                    elif tx_type == 'DEPOSIT' and transaction.to_account:
                        cursor.execute(
                            """
                            INSERT INTO transaction_logs (
                                transaction_id, account_id, amount, transaction_type, details
                            ) VALUES (%s, %s, %s, %s, %s)
                            """,
                            (
                                transaction.id,
                                transaction.to_account,
                                transaction.amount,
                                tx_type,
                                f"Deposit to account {transaction.to_account}",
                            ),
                        )
                    elif tx_type == 'TRANSFER':
                        # Log from account (debit)
                        if transaction.from_account:
                            cursor.execute(
                                """
                                INSERT INTO transaction_logs (
                                    transaction_id, account_id, amount, transaction_type, details
                                ) VALUES (%s, %s, %s, %s, %s)
                                """,
                                (
                                    transaction.id,
                                    transaction.from_account,
                                    transaction.amount,
                                    'TRANSFER',
                                    f"Transfer from {transaction.from_account} to {transaction.to_account}",
                                ),
                            )
                        # Log to account (credit)
                        if transaction.to_account:
                            cursor.execute(
                                """
                                INSERT INTO transaction_logs (
                                    transaction_id, account_id, amount, transaction_type, details
                                ) VALUES (%s, %s, %s, %s, %s)
                                """,
                                (
                                    transaction.id,
                                    transaction.to_account,
                                    transaction.amount,
                                    'TRANSFER',
                                    f"Transfer from {transaction.from_account} to {transaction.to_account}",
                                ),
                            )
                    
                    # Update account balances based on transaction type
                    if tx_type == 'WITHDRAWAL' and transaction.from_account:
                        cursor.execute(
                            """
                            UPDATE accounts SET balance = balance - %s 
                            WHERE account_no = %s
                            """,
                            (transaction.amount, transaction.from_account),
                        )
                    
                    elif tx_type == 'DEPOSIT' and transaction.to_account:
                        cursor.execute(
                            """
                            UPDATE accounts SET balance = balance + %s 
                            WHERE account_no = %s
                            """,
                            (transaction.amount, transaction.to_account),
                        )
                    
                    elif tx_type == 'TRANSFER':
                        # Debit from source account
                        if transaction.from_account:
                            cursor.execute(
                                """
                                UPDATE accounts SET balance = balance - %s 
                                WHERE account_no = %s
                                """,
                                (transaction.amount, transaction.from_account),
                            )
                        # Credit to destination account
                        if transaction.to_account:
                            cursor.execute(
                                """
                                UPDATE accounts SET balance = balance + %s 
                                WHERE account_no = %s
                                """,
                                (transaction.amount, transaction.to_account),
                            )
                    
                    self._logger.info(
                        f"Transaction recorded: id={result['id']} "
                        f"type={transaction.transaction_type.value} "
                        f"amount={transaction.amount}"
                    )
        except Exception as e:
            self._logger.error(f"Error recording transaction: {e}")
            raise

    def list_by_date(self, d: date) -> List[Transaction]:
        """List all transactions for a specific date.

        Args:
            d: Date to query

        Returns:
            List of Transaction objects for the date
        """
        try:
            with self._db.read_only() as cursor:
                cursor.execute(
                    """
                    SELECT * FROM transactions
                    WHERE transaction_date = %s
                    ORDER BY created_at
                    """,
                    (d,),
                )
                rows = cursor.fetchall()
                return [self._row_to_transaction(row) for row in rows]
        except Exception as e:
            self._logger.error(f"Error listing transactions for date {d}: {e}")
            return []

    def list_for_account_on_date(self, account_id: int, d: date) -> List[Transaction]:
        """List all transactions for an account on a specific date.

        Args:
            account_id: Account number
            d: Date to query

        Returns:
            List of Transaction objects for the account on the date
        """
        try:
            with self._db.read_only() as cursor:
                cursor.execute(
                    """
                    SELECT * FROM transactions
                    WHERE transaction_date = %s
                    AND (from_account = %s OR to_account = %s)
                    ORDER BY created_at
                    """,
                    (d, account_id, account_id),
                )
                rows = cursor.fetchall()
                return [self._row_to_transaction(row) for row in rows]
        except Exception as e:
            self._logger.error(
                f"Error listing transactions for account {account_id} on date {d}: {e}"
            )
            return []

    def list_for_account(self, account_id: int) -> List[Transaction]:
        """List all transactions for an account (all dates).

        Args:
            account_id: Account number

        Returns:
            List of all Transaction objects for the account
        """
        try:
            with self._db.read_only() as cursor:
                cursor.execute(
                    """
                    SELECT * FROM transactions
                    WHERE from_account = %s OR to_account = %s
                    ORDER BY transaction_date DESC, created_at DESC
                    """,
                    (account_id, account_id),
                )
                rows = cursor.fetchall()
                return [self._row_to_transaction(row) for row in rows]
        except Exception as e:
            self._logger.error(f"Error listing transactions for account {account_id}: {e}")
            return []

    @staticmethod
    def _row_to_transaction(row: dict) -> Transaction:
        """Convert database row to domain model.

        Args:
            row: Database row (as dict from RealDictCursor)

        Returns:
            Transaction domain object
        """
        from enums import TransactionType

        return Transaction(
            id=row['id'],
            date=row['transaction_date'],
            from_account=row['from_account'],
            to_account=row['to_account'],
            amount=float(row['amount']),
            transaction_type=TransactionType(row['transaction_type']),
            description=row['description'] or "",
            created_at=row['created_at'],
        )
