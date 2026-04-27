from __future__ import annotations

import json
from collections import defaultdict, deque
from dataclasses import dataclass
from typing import Callable, Protocol

from .events import Event, Topic


EventHandler = Callable[[Event], None]


class Broker(Protocol):
    def publish(self, event: Event) -> None:
        ...

    def subscribe(self, topic: Topic, handler: EventHandler) -> None:
        ...


@dataclass
class PublishedEvent:
    event: Event
    delivered_to: int


class InMemoryBroker:
    """Deterministic pub-sub broker for tests and local demos."""

    def __init__(self) -> None:
        self._subscribers: dict[Topic, list[EventHandler]] = defaultdict(list)
        self.published: list[PublishedEvent] = []
        self.dead_letters: list[tuple[Event, str]] = []
        self._offline_topics: set[Topic] = set()
        self._delayed_events: deque[Event] = deque()

    def subscribe(self, topic: Topic, handler: EventHandler) -> None:
        self._subscribers[topic].append(handler)

    def set_topic_offline(self, topic: Topic, offline: bool = True) -> None:
        if offline:
            self._offline_topics.add(topic)
        else:
            self._offline_topics.discard(topic)

    def publish(self, event: Event) -> None:
        handlers = list(self._subscribers.get(event.topic, []))
        record = PublishedEvent(event, 0)
        self.published.append(record)
        if event.topic in self._offline_topics:
            self._delayed_events.append(event)
            return

        delivered = 0
        for handler in handlers:
            try:
                handler(event)
                delivered += 1
            except Exception as exc:  # pragma: no cover - defensive broker path
                self.dead_letters.append((event, str(exc)))
        record.delivered_to = delivered

    def flush_delayed(self) -> None:
        delayed = list(self._delayed_events)
        self._delayed_events.clear()
        for event in delayed:
            self.publish(event)


class RedisBroker:
    """Thin Redis pub-sub adapter.

    Tests use InMemoryBroker. This adapter documents how the production broker
    boundary would connect to Redis without forcing Redis into local unit tests.
    """

    def __init__(self, redis_client: object) -> None:
        self.redis_client = redis_client

    def publish(self, event: Event) -> None:
        self.redis_client.publish(event.topic.value, json.dumps(event.to_dict()))

    def subscribe(self, topic: Topic, handler: EventHandler) -> None:
        pubsub = self.redis_client.pubsub()
        pubsub.subscribe(topic.value)
        for message in pubsub.listen():
            if message.get("type") != "message":
                continue
            data = json.loads(message["data"])
            handler(Event.from_dict(data))
