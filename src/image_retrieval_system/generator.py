from __future__ import annotations

import random
from dataclasses import dataclass
from typing import Iterable

from .broker import Broker
from .events import Event, Topic, make_event


@dataclass
class EventGenerator:
    broker: Broker
    seed: int = 530

    def generate_image_submissions(self, count: int) -> list[Event]:
        rng = random.Random(self.seed)
        events = []
        choices = ["street", "cat", "hospital", "generic"]
        for index in range(count):
            image_id = f"img_{1000 + index}"
            label = rng.choice(choices)
            events.append(
                make_event(
                    Topic.IMAGE_SUBMITTED,
                    {
                        "image_id": image_id,
                        "path": f"images/{label}_{image_id}.jpg",
                        "source": f"camera_{rng.choice(['A', 'B', 'C'])}",
                    },
                    event_id=f"evt_seed_{self.seed}_{index}",
                )
            )
        return events

    def publish_generated(self, count: int) -> list[Event]:
        events = self.generate_image_submissions(count)
        for event in events:
            self.broker.publish(event)
        return events

    def replay(self, events: Iterable[dict]) -> list[Event]:
        replayed = []
        for raw in events:
            event = Event.from_dict(raw)
            self.broker.publish(event)
            replayed.append(event)
        return replayed
