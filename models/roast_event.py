from dataclasses import dataclass
from enum import Enum


class EventSource(str, Enum):
    MANUAL = "manual"
    AUTO = "auto"
    AI = "ai"
    IMPORTED = "imported"


@dataclass
class RoastEventRecord:
    name: str
    timestamp: int
    bt: float
    et: float
    ror: float
    gas: float
    fan: float
    source: EventSource
    confidence: float = 1.0
    edited: bool = False
    notes: str = ""

    def time_mmss(self) -> str:
        minutes = self.timestamp // 60
        seconds = self.timestamp % 60
        return f"{minutes:02d}:{seconds:02d}"