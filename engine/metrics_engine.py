from dataclasses import dataclass

from core.knowledge.development import DEVELOPMENT
from models.roast_event import RoastEventRecord


@dataclass
class RoastMetrics:
    total_time: int = 0

    drying_time: int = 0
    maillard_time: int = 0
    development_time: int = 0
    development_ratio: float = 0.0

    dry_end_time: int | None = None
    first_crack_time: int | None = None
    drop_time: int | None = None

    status: str = "Waiting"


class MetricsEngine:
    def calculate(
        self,
        events: list[RoastEventRecord],
        current_time: int,
    ) -> RoastMetrics:
        event_times = {event.name: event.timestamp for event in events}

        charge = event_times.get("Charge", 0)
        dry_end = event_times.get("Dry End")
        fc_start = event_times.get("First Crack Start")
        drop = event_times.get("Drop")

        total_time = drop if drop is not None else current_time

        drying_time = 0
        maillard_time = 0
        development_time = 0
        development_ratio = 0.0

        if dry_end is not None:
            drying_time = dry_end - charge

        if dry_end is not None and fc_start is not None:
            maillard_time = fc_start - dry_end

        if fc_start is not None:
            end_time = drop if drop is not None else current_time
            development_time = max(0, end_time - fc_start)

        if total_time > 0 and development_time > 0:
            development_ratio = development_time / total_time * 100

        return RoastMetrics(
            total_time=total_time,
            drying_time=drying_time,
            maillard_time=maillard_time,
            development_time=development_time,
            development_ratio=development_ratio,
            dry_end_time=dry_end,
            first_crack_time=fc_start,
            drop_time=drop,
            status=self._status(development_ratio),
        )

    def _status(self, development_ratio: float) -> str:
        if development_ratio == 0:
            return "Waiting"

        good_min = DEVELOPMENT["good_ratio_min"]
        good_max = DEVELOPMENT["good_ratio_max"]

        if good_min <= development_ratio <= good_max:
            return "Good"

        if development_ratio < good_min:
            return "Short Development"

        return "Long Development"