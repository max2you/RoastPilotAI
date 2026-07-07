from dataclasses import dataclass
from models.roast_event import RoastEventRecord


@dataclass
class TimelineSegment:
    name: str
    start_time: int
    end_time: int
    source: str  # expected / active / actual


class TimelineEngine:
    def __init__(self):
        self.total_time = 1140

        self.expected_events = {
            "Charge": 0,
            "Turning Point": 90,
            "Dry End": 360,
            "First Crack Start": 600,
            "First Crack End": 660,
            "Drop": 960,
        }

    def build_segments(
        self,
        events: list[RoastEventRecord],
        current_time: int = 0,
    ) -> list[TimelineSegment]:
        event_times = dict(self.expected_events)
        actual_names = set()

        for event in events:
            event_times[event.name] = event.timestamp
            actual_names.add(event.name)

        segments = []

        charge_time = event_times["Charge"]
        dry_end_time = event_times["Dry End"]
        fc_start_time = event_times["First Crack Start"]
        drop_time = event_times["Drop"]

        # Moisture / Drying: Charge -> Dry End
        if "Dry End" in actual_names:
            segments.append(
                TimelineSegment(
                    "Moisture / Drying",
                    charge_time,
                    dry_end_time,
                    "actual",
                )
            )
        else:
            active_end = max(charge_time, current_time)
            if active_end > charge_time:
                segments.append(
                    TimelineSegment(
                        "Moisture / Drying",
                        charge_time,
                        active_end,
                        "active",
                    )
                )
            else:
                segments.append(
                    TimelineSegment(
                        "Moisture / Drying",
                        charge_time,
                        dry_end_time,
                        "expected",
                    )
                )

        # Maillard: Dry End -> First Crack Start
        if "Dry End" in actual_names:
            if "First Crack Start" in actual_names:
                segments.append(
                    TimelineSegment(
                        "Maillard",
                        dry_end_time,
                        fc_start_time,
                        "actual",
                    )
                )
            else:
                active_end = max(dry_end_time, current_time)
                segments.append(
                    TimelineSegment(
                        "Maillard",
                        dry_end_time,
                        active_end,
                        "active",
                    )
                )
        else:
            segments.append(
                TimelineSegment(
                    "Maillard",
                    self.expected_events["Dry End"],
                    self.expected_events["First Crack Start"],
                    "expected",
                )
            )

        # Development: First Crack Start -> Drop
        if "First Crack Start" in actual_names:
            if "Drop" in actual_names:
                segments.append(
                    TimelineSegment(
                        "Development",
                        fc_start_time,
                        drop_time,
                        "actual",
                    )
                )
            else:
                active_end = max(fc_start_time, current_time)
                segments.append(
                    TimelineSegment(
                        "Development",
                        fc_start_time,
                        active_end,
                        "active",
                    )
                )
        else:
            segments.append(
                TimelineSegment(
                    "Development",
                    self.expected_events["First Crack Start"],
                    self.expected_events["Drop"],
                    "expected",
                )
            )

        return segments