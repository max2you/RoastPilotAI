from dataclasses import dataclass, field
from models.roast_event import RoastEventRecord


@dataclass
class RoastState:
    time: int = 0

    bt: float = 0.0
    et: float = 0.0
    ror: float = 0.0

    gas: float = 0.0
    fan: float = 0.0
    drum: float = 0.0

    phase: str = "Ready"

    bean_surface_temp: float = 0.0
    bean_core_temp: float = 0.0
    drum_wall_temp: float = 0.0
    burner_temp: float = 0.0

    events: list[RoastEventRecord] = field(default_factory=list)

    def time_mmss(self) -> str:
        return f"{self.time // 60:02d}:{self.time % 60:02d}"