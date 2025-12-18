from dataclasses import dataclass
from typing import Optional
from .account import Account

@dataclass
class CurrentAccount(Account):
    """Current account for businesses."""
    company_name: Optional[str] = None
    website: Optional[str] = None
    registration_no: Optional[str] = None
