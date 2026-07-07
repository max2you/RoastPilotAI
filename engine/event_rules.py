from dataclasses import dataclass

from core.knowledge.drying import DRY_END
from core.knowledge.first_crack import FIRST_CRACK
from core.knowledge.roast_levels import ROAST_LEVELS


@dataclass
class EventRule:
    name: str
    bt_threshold: float | None = None
    min_ror: float | None = None
    max_ror: float | None = None
    min_time: int = 0
    after_event: str | None = None
    auto_enabled: bool = True


DEFAULT_EVENT_RULES = [
    EventRule(
        "Dry End",
        bt_threshold=DRY_END["target_bt"],
        min_ror=3.0,
        min_time=120,
        after_event="Turning Point",
    ),
    EventRule(
        "First Crack Start",
        bt_threshold=FIRST_CRACK["start_bt"],
        min_ror=3.0,
        min_time=180,
        after_event="Dry End",
    ),
    EventRule(
        "First Crack End",
        bt_threshold=FIRST_CRACK["end_bt"],
        min_time=30,
        after_event="First Crack Start",
    ),
    EventRule(
        "Second Crack Start",
        bt_threshold=ROAST_LEVELS["dark"]["drop_bt"] - 0.5,
        min_time=60,
        after_event="First Crack End",
    ),
    EventRule(
        "Second Crack End",
        bt_threshold=225.0,
        min_time=30,
        after_event="Second Crack Start",
    ),
    EventRule(
        "Drop",
        bt_threshold=ROAST_LEVELS["medium"]["drop_bt"],
        auto_enabled=False,
    ),
]