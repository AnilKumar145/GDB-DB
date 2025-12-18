"""Withdrawal service for fund withdrawals."""

from datetime import date
from domain.models import Transaction, Account
from enums import TransactionType
from repository.interfaces import IAccountRepository, ITransactionRepository, ITransactionLogRepository
from gdb_logging.logger import LoggerProtocol
from exceptions import (
    AccountNotActiveException,
    InsufficientFundsException,
    WithdrawalFailedException,
)
from utils.validators import AccountValidator


class WithdrawalService:
    """Handles withdrawal operations."""

    def __init__(
        self,
        account_repo: IAccountRepository,
        tx_repo: ITransactionRepository,
        log_repo: ITransactionLogRepository,
        logger: LoggerProtocol,
    ) -> None:
        self._accounts = account_repo
        self._tx = tx_repo
        self._logs = log_repo
        self._logger = logger

    def withdraw(self, tx_id: int, account_id: int, amount: float, pin: str = "") -> Transaction:
        """Withdraw funds from an account.

        Args:
            tx_id: Transaction ID
            account_id: Account to withdraw from
            amount: Amount to withdraw
            pin: Account PIN for verification

        Returns:
            Transaction record

        Raises:
            AccountNotActiveException: if account is inactive
            InsufficientFundsException: if balance is insufficient
            WithdrawalFailedException: for other failures
        """
        try:
            # Validate PIN
            AccountValidator.validate_pin_not_empty(pin)
            AccountValidator.validate_pin_format(pin)
            
            # Validate amount
            AccountValidator.validate_positive_amount(amount)

            # Get account
            acc = self._accounts.get(account_id)
            if acc is None:
                raise WithdrawalFailedException(f"Account {account_id} not found")

            # Verify PIN
            AccountValidator.validate_pin_match(pin, acc.pin)

            # Check account active
            if not acc.is_active:
                raise AccountNotActiveException(f"Account {account_id} is inactive")

            # Check balance
            if acc.balance < amount:
                raise InsufficientFundsException(
                    f"Insufficient funds. Balance: {acc.balance}, Requested: {amount}"
                )

            # Perform withdrawal
            acc.balance -= amount
            self._accounts.update(acc)

            # Create transaction record
            tx = Transaction(
                id=tx_id,
                date=date.today(),
                from_account=account_id,
                to_account=None,
                amount=amount,
                transaction_type=TransactionType.WITHDRAWAL,
                description="Withdrawal from ATM/Teller",
            )
            self._tx.add(tx)

            self._logger.info(f"Withdrawal {tx_id}: Account {account_id}, Amount: {amount}")
            return tx

        except (AccountNotActiveException, InsufficientFundsException):
            raise
        except Exception as e:
            self._logger.error(f"Withdrawal failed: {e}")
            raise WithdrawalFailedException(str(e))
