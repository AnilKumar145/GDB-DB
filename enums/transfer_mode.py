from enum import Enum

class TransferMode(Enum):
    SAME_BANK = "same_bank"
    NEFT = "neft"
    RTGS = "rtgs"
    IMPS = "imps"
