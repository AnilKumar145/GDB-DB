"""Enumerations for GDB domain."""
from enum import Enum


class Privilege(Enum):
    """Account privilege levels with transfer limits."""
    PREMIUM = ("premium", 100000.0)
    GOLD = ("gold", 50000.0)
    SILVER = ("silver", 25000.0)

    def __init__(self, code: str, limit: float):
        self.code = code
        self.limit = limit


class TransactionType(Enum):
    """Types of transactions."""
    WITHDRAWAL = "WITHDRAWAL"
    DEPOSIT = "DEPOSIT"
    TRANSFER = "TRANSFER"


class TransferMode(Enum):
    """Transfer modes."""
    SAME_BANK = "same_bank"
    NEFT = "neft"
    RTGS = "rtgs"
    IMPS = "imps"


class AccountStatus(Enum):
    """Account status."""
    ACTIVE = "active"
    INACTIVE = "inactive"
    CLOSED = "closed"
    SUSPENDED = "suspended"
