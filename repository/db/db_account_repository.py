"""Database-backed Account Repository implementation.

Implements IAccountRepository using PostgreSQL with explicit SQL queries.
Converts database rows to domain models and vice versa.
"""

from typing import Optional, List
from datetime import datetime
from domain.models import Account, SavingsAccount, CurrentAccount
from repository.interfaces import IAccountRepository
from exceptions import AccountCreationException
from gdb_logging.logger import LoggerProtocol
from .db_session import DatabaseSession


class DatabaseAccountRepository(IAccountRepository):
    """PostgreSQL-backed account repository.

    Responsibilities:
    - Persist/retrieve accounts from database
    - Convert database rows ↔ domain models
    - Handle SQL queries only (no business logic)
    - Raise domain exceptions
    """

    def __init__(self, db_session: DatabaseSession, logger_: LoggerProtocol):
        """Initialize database account repository.

        Args:
            db_session: DatabaseSession for database access
            logger_: Logger for audit trails
        """
        self._db = db_session
        self._logger = logger_

    def add(self, account: Account) -> None:
        """Add new account to database.

        Args:
            account: Account domain object

        Raises:
            AccountCreationException: if insert fails
        """
        try:
            with self._db.transaction() as cursor:
                # Determine account type
                account_type = (
                    "SavingsAccount" if isinstance(account, SavingsAccount)
                    else "CurrentAccount" if isinstance(account, CurrentAccount)
                    else "Account"
                )

                # Get next account number from sequence
                cursor.execute("SELECT nextval('account_no_seq')")
                account_no = cursor.fetchone()[0]

                # Base account fields
                cursor.execute(
                    """
                    INSERT INTO accounts (
                        account_no, owner, account_type, balance, currency, privilege,
                        pin, is_active, activated_date, closed_date,
                        date_of_birth, gender, phone_no,
                        company_name, website, registration_no
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    RETURNING id, account_no
                    """,
                    (
                        account_no,  # Use generated account_no from sequence
                        account.owner,
                        account_type,
                        account.balance,
                        account.currency,
                        account.privilege.name,
                        account.pin,
                        account.is_active,
                        account.activated_date,
                        account.closed_date,
                        # Savings fields
                        getattr(account, 'date_of_birth', None),
                        getattr(account, 'gender', None),
                        getattr(account, 'phone_no', None),
                        # Current fields
                        getattr(account, 'company_name', None),
                        getattr(account, 'website', None),
                        getattr(account, 'registration_no', None),
                    ),
                )
                result = cursor.fetchone()
                if result:
                    account.id = result['account_no']  # Store the actual account_no, not the id
                    self._logger.info(
                        f"Account created in database: account_no={result['account_no']} "
                        f"type={account_type} owner={account.owner}"
                    )
        except Exception as e:
            self._logger.error(f"Account creation failed: {e}")
            raise AccountCreationException(f"Failed to create account: {e}")

    def get(self, account_id: int) -> Optional[Account]:
        """Get account by account number (account_no).

        Args:
            account_id: Account number (e.g., 1000, 1001, etc.)

        Returns:
            Account domain object or None if not found
        """
        try:
            with self._db.read_only() as cursor:
                cursor.execute(
                    """
                    SELECT * FROM accounts WHERE account_no = %s
                    """,
                    (account_id,),
                )
                row = cursor.fetchone()
                if not row:
                    return None
                return self._row_to_account(row)
        except Exception as e:
            self._logger.error(f"Error retrieving account {account_id}: {e}")
            return None

    def update(self, account: Account) -> None:
        """Update existing account.

        Args:
            account: Account domain object with updated values

        Raises:
            KeyError: if account not found
        """
        try:
            with self._db.transaction() as cursor:
                cursor.execute(
                    """
                    UPDATE accounts SET
                        balance = %s,
                        privilege = %s,
                        pin = %s,
                        is_active = %s,
                        activated_date = %s,
                        closed_date = %s,
                        date_of_birth = %s,
                        gender = %s,
                        phone_no = %s,
                        company_name = %s,
                        website = %s,
                        registration_no = %s
                    WHERE id = %s
                    """,
                    (
                        account.balance,
                        account.privilege.name,
                        account.pin,
                        account.is_active,
                        account.activated_date,
                        account.closed_date,
                        getattr(account, 'date_of_birth', None),
                        getattr(account, 'gender', None),
                        getattr(account, 'phone_no', None),
                        getattr(account, 'company_name', None),
                        getattr(account, 'website', None),
                        getattr(account, 'registration_no', None),
                        account.db_id,
                    ),
                )
                if cursor.rowcount == 0:
                    raise KeyError(f"Account {account.id} (db_id={account.db_id}) not found")
                self._logger.info(f"Account updated: {account.id}")
        except KeyError:
            raise
        except Exception as e:
            self._logger.error(f"Error updating account {account.id}: {e}")
            raise KeyError(f"Failed to update account: {e}")

    def list_by_owner(self, owner: str) -> List[Account]:
        """List all accounts for an owner.

        Args:
            owner: Username

        Returns:
            List of Account objects
        """
        try:
            with self._db.read_only() as cursor:
                cursor.execute(
                    """
                    SELECT * FROM accounts WHERE owner = %s ORDER BY created_at
                    """,
                    (owner,),
                )
                rows = cursor.fetchall()
                return [self._row_to_account(row) for row in rows]
        except Exception as e:
            self._logger.error(f"Error listing accounts for owner {owner}: {e}")
            return []

    def list_all(self) -> List[Account]:
        """List all accounts.

        Returns:
            List of all Account objects
        """
        try:
            with self._db.read_only() as cursor:
                cursor.execute(
                    """
                    SELECT * FROM accounts ORDER BY created_at
                    """
                )
                rows = cursor.fetchall()
                return [self._row_to_account(row) for row in rows]
        except Exception as e:
            self._logger.error(f"Error listing all accounts: {e}")
            return []

    @staticmethod
    def _row_to_account(row: dict) -> Account:
        """Convert database row to domain model.

        Args:
            row: Database row (as dict from RealDictCursor)

        Returns:
            Account, SavingsAccount, or CurrentAccount domain object
        """
        # Import Privilege enum
        from enums import Privilege

        # Common fields
        account_type = row['account_type']
        privilege = Privilege[row['privilege']]

        # Create appropriate account type
        if account_type == 'SavingsAccount':
            account = SavingsAccount(
                id=row['account_no'],  # Use account_no, not database id
                owner=row['owner'],
                balance=float(row['balance']),
                currency=row['currency'],
                privilege=privilege,
                pin=row['pin'] or "",
                is_active=row['is_active'],
                activated_date=row['activated_date'],
                closed_date=row['closed_date'],
                date_of_birth=row['date_of_birth'],
                gender=row['gender'],
                phone_no=row['phone_no'],
                db_id=row['id'],  # Store database primary key
            )
        elif account_type == 'CurrentAccount':
            account = CurrentAccount(
                id=row['account_no'],  # Use account_no, not database id
                owner=row['owner'],
                balance=float(row['balance']),
                currency=row['currency'],
                privilege=privilege,
                pin=row['pin'] or "",
                is_active=row['is_active'],
                activated_date=row['activated_date'],
                closed_date=row['closed_date'],
                company_name=row['company_name'],
                website=row['website'],
                registration_no=row['registration_no'],
                db_id=row['id'],  # Store database primary key
            )
        else:
            # Fallback to base Account
            account = Account(
                id=row['account_no'],  # Use account_no, not database id
                owner=row['owner'],
                balance=float(row['balance']),
                currency=row['currency'],
                privilege=privilege,
                pin=row['pin'] or "",
                is_active=row['is_active'],
                activated_date=row['activated_date'],
                closed_date=row['closed_date'],
                db_id=row['id'],  # Store database primary key
            )

        return account
