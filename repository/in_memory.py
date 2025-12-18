from typing import Dict, List, Optional
from datetime import date
from domain.models import Account, Transaction, User, TransactionLog
from repository.interfaces import IAccountRepository, ITransactionRepository, IUserRepository, ITransactionLogRepository


class InMemoryAccountRepository(IAccountRepository):
    """In-memory account repo using dict[int, Account]."""

    def __init__(self) -> None:
        self._store: Dict[int, Account] = {}

    def add(self, account: Account) -> None:
        self._store[account.id] = account

    def get(self, account_id: int) -> Optional[Account]:
        return self._store.get(account_id)

    def update(self, account: Account) -> None:
        if account.id not in self._store:
            raise KeyError("Account not found")
        self._store[account.id] = account

    def list_by_owner(self, owner: str) -> List[Account]:
        return [a for a in self._store.values() if a.owner == owner]

    def list_all(self) -> List[Account]:
        return list(self._store.values())


class InMemoryTransactionRepository(ITransactionRepository):
    """In-memory transaction repo using dict[date, list[Transaction]]."""

    def __init__(self) -> None:
        self._store: Dict[date, List[Transaction]] = {}

    def add(self, transaction: Transaction) -> None:
        self._store.setdefault(transaction.date, []).append(transaction)

    def list_by_date(self, d: date) -> List[Transaction]:
        return list(self._store.get(d, []))

    def list_for_account_on_date(self, account_id: int, d: date) -> List[Transaction]:
        return [t for t in self._store.get(d, []) if t.from_account == account_id or t.to_account == account_id]

    def list_for_account(self, account_id: int) -> List[Transaction]:
        result = []
        for tx_list in self._store.values():
            result.extend([t for t in tx_list if t.from_account == account_id or t.to_account == account_id])
        return result


class InMemoryTransactionLogRepository(ITransactionLogRepository):
    """In-memory transaction log repo using dict[date, list[TransactionLog]]."""

    def __init__(self) -> None:
        self._store: Dict[date, List[TransactionLog]] = {}

    def add(self, log: TransactionLog) -> None:
        d = log.timestamp.date()
        self._store.setdefault(d, []).append(log)

    def list_by_date(self, d: date) -> List[TransactionLog]:
        return list(self._store.get(d, []))

    def list_by_account_id(self, account_id: int) -> List[TransactionLog]:
        result = []
        for log_list in self._store.values():
            result.extend([l for l in log_list if l.account_id == account_id])
        return result

    def list_all(self) -> List[TransactionLog]:
        result = []
        for log_list in self._store.values():
            result.extend(log_list)
        return result


class InMemoryUserRepository(IUserRepository):
    """In-memory user repo using dict[str, User]."""

    def __init__(self) -> None:
        self._store: Dict[str, User] = {}

    def add(self, user: User) -> None:
        self._store[user.username] = user

    def get(self, username: str) -> Optional[User]:
        return self._store.get(username)

    def update(self, user: User) -> None:
        if user.username not in self._store:
            raise KeyError("User not found")
        self._store[user.username] = user

    def list_all(self) -> List[User]:
        return list(self._store.values())
