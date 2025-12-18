from repository.interfaces import ITransactionRepository
from domain.models import Transaction
from gdb_logging.logger import LoggerProtocol


class TransactionManager:
    """Handles transaction persistence via ITransactionRepository only."""

    def __init__(self, repo: ITransactionRepository, logger: LoggerProtocol) -> None:
        self._repo = repo
        self._logger = logger

    def record(self, tx: Transaction) -> None:
        self._repo.add(tx)
        self._logger.info(f"Transaction recorded: {tx.id} date={tx.date} amount={tx.amount}")

    def list_by_date(self, d):
        return self._repo.list_by_date(d)
