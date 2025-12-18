from dataclasses import dataclass
from datetime import date
from typing import Optional
from .account import Account

@dataclass
class SavingsAccount(Account):
    """Savings account with personal customer details."""
    date_of_birth: Optional[date] = None
    gender: Optional[str] = None
    phone_no: Optional[str] = None
