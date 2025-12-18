from dataclasses import dataclass, field
from datetime import datetime

@dataclass
class User:
    """Represents a bank user/customer."""
    username: str
    full_name: str
    password: str = ""
    created_at: datetime = field(default_factory=datetime.utcnow)
    is_active: bool = True
