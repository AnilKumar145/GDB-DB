from enum import Enum

class Privilege(Enum):
    PREMIUM = ("premium", 100000.0)
    GOLD = ("gold", 50000.0)
    SILVER = ("silver", 25000.0)

    def __init__(self, code: str, limit: float):
        self.code = code
        self.limit = limit
