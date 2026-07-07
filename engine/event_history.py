from models.roast_event import RoastEventRecord


class EventHistory:
    def __init__(self):
        self.events: list[RoastEventRecord] = []

    def add(self, event: RoastEventRecord) -> None:
        if self.has_event(event.name):
            return
        self.events.append(event)

    def has_event(self, name: str) -> bool:
        return any(event.name == name for event in self.events)

    def all(self) -> list[RoastEventRecord]:
        return self.events

    def clear(self) -> None:
        self.events.clear()