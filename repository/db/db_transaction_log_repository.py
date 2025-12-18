"""Database-backed Transaction Log Repository implementation.

Implements ITransactionLogRepository using PostgreSQL with explicit SQL queries.
Converts database rows to domain models and vice versa.
"""

from typing import Optional, List
from datetime import date, datetime
from domain.models import TransactionLog
from repository.interfaces import ITransactionLogRepository
from gdb_logging.logger import LoggerProtocol
from .db_session import DatabaseSession
import logging

logger = logging.getLogger(__name__)


class DatabaseTransactionLogRepository(ITransactionLogRepository):
    """PostgreSQL-backed transaction log repository for audit trails.

    Responsibilities:
    - Persist/retrieve transaction logs from database
    - Convert database rows ↔ domain models
    - Handle SQL queries only (no business logic)
    """

    def __init__(self, db_session: DatabaseSession, logger_: LoggerProtocol):
        """Initialize database transaction log repository.

        Args:
            db_session: DatabaseSession for database access
            logger_: Logger for audit trails
        """
        self._db = db_session
        self._logger = logger_

    def add(self, log: TransactionLog) -> None:
        """Add new transaction log entry to database.

        Args:
            log: TransactionLog domain object
        """
        try:
            with self._db.transaction() as cursor:
                cursor.execute(
                    """
                    INSERT INTO transaction_logs (
                        transaction_id, account_id, amount, transaction_type,
                        timestamp, details
                    ) VALUES (%s, %s, %s, %s, %s, %s)
                    RETURNING id
                    """,
                    (
                        log.transaction_id,
                        log.account_id,
                        log.amount,
                        log.transaction_type.value,
                        log.timestamp,
                        log.details,
                    ),
                )
                result = cursor.fetchone()
                if result:
                    log.id = result['id']
                    self._logger.info(
                        f"Transaction log recorded: id={result['id']} "
                        f"account={log.account_id} amount={log.amount}"
                    )
        except Exception as e:
            self._logger.error(f"Error recording transaction log: {e}")
            raise

    def list_by_date(self, d: date) -> List[TransactionLog]:
        """List all transaction logs for a specific date.

        Args:
            d: Date to query

        Returns:
            List of TransactionLog objects for the date
        """
        try:
            with self._db.read_only() as cursor:
                cursor.execute(
                    """
                    SELECT * FROM transaction_logs
                    WHERE DATE(timestamp) = %s
                    ORDER BY timestamp DESC
                    """,
                    (d,),
                )
                rows = cursor.fetchall()
                return [self._row_to_transaction_log(row) for row in rows]
        except Exception as e:
            self._logger.error(f"Error listing transaction logs for date {d}: {e}")
            return []

    def list_by_account_id(self, account_id: int) -> List[TransactionLog]:
        """List all transaction logs for an account.

        Args:
            account_id: Account number

        Returns:
            List of TransactionLog objects for the account
        """
        try:
            with self._db.read_only() as cursor:
                cursor.execute(
                    """
                    SELECT * FROM transaction_logs
                    WHERE account_id = %s
                    ORDER BY timestamp DESC
                    """,
                    (account_id,),
                )
                rows = cursor.fetchall()
                return [self._row_to_transaction_log(row) for row in rows]
        except Exception as e:
            self._logger.error(
                f"Error listing transaction logs for account {account_id}: {e}"
            )
            return []

    def list_all(self) -> List[TransactionLog]:
        """List all transaction logs.

        Returns:
            List of all TransactionLog objects
        """
        try:
            with self._db.read_only() as cursor:
                cursor.execute(
                    """
                    SELECT * FROM transaction_logs
                    ORDER BY timestamp DESC
                    """
                )
                rows = cursor.fetchall()
                return [self._row_to_transaction_log(row) for row in rows]
        except Exception as e:
            self._logger.error(f"Error listing all transaction logs: {e}")
            return []

    @staticmethod
    def _row_to_transaction_log(row: dict) -> TransactionLog:
        """Convert database row to domain model.

        Args:
            row: Database row (as dict from RealDictCursor)

        Returns:
            TransactionLog domain object
        """
        from enums import TransactionType

        return TransactionLog(
            id=row['id'],
            transaction_id=row['transaction_id'],
            account_id=row['account_id'],
            amount=float(row['amount']),
            transaction_type=TransactionType(row['transaction_type']),
            timestamp=row['timestamp'],
            details=row['details'] or "",
        )
