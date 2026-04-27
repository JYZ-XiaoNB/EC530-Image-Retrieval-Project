from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import StrEnum
from typing import Any
from uuid import uuid4


class Topic(StrEnum):
    IMAGE_SUBMITTED = "image.submitted"
    INFERENCE_COMPLETED = "inference.completed"
    ANNOTATION_STORED = "annotation.stored"
    EMBEDDING_CREATED = "embedding.created"
    ANNOTATION_CORRECTED = "annotation.corrected"
    QUERY_SUBMITTED = "query.submitted"
    QUERY_COMPLETED = "query.completed"


REQUIRED_PAYLOAD_KEYS: dict[Topic, set[str]] = {
    Topic.IMAGE_SUBMITTED: {"image_id", "path", "source"},
    Topic.INFERENCE_COMPLETED: {"image_id", "objects", "model_version"},
    Topic.ANNOTATION_STORED: {"image_id"},
    Topic.EMBEDDING_CREATED: {"image_id", "embedding"},
    Topic.ANNOTATION_CORRECTED: {"image_id", "corrections"},
    Topic.QUERY_SUBMITTED: {"query_id", "query_type", "value", "top_k"},
    Topic.QUERY_COMPLETED: {"query_id", "results"},
}


def utc_now_iso() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")


@dataclass(frozen=True)
class Event:
    topic: Topic
    payload: dict[str, Any]
    event_id: str = field(default_factory=lambda: f"evt_{uuid4().hex}")
    timestamp: str = field(default_factory=utc_now_iso)
    type: str = "publish"

    def to_dict(self) -> dict[str, Any]:
        return {
            "type": self.type,
            "topic": self.topic.value,
            "event_id": self.event_id,
            "timestamp": self.timestamp,
            "payload": self.payload,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "Event":
        validate_event_dict(data)
        return cls(
            type=data["type"],
            topic=Topic(data["topic"]),
            event_id=data["event_id"],
            timestamp=data["timestamp"],
            payload=data["payload"],
        )


def validate_event_dict(data: dict[str, Any]) -> None:
    if not isinstance(data, dict):
        raise ValueError("event must be a dictionary")

    for key in ("type", "topic", "event_id", "timestamp", "payload"):
        if key not in data:
            raise ValueError(f"missing required event field: {key}")

    if data["type"] != "publish":
        raise ValueError("event type must be 'publish'")

    try:
        topic = Topic(data["topic"])
    except ValueError as exc:
        raise ValueError(f"unknown topic: {data['topic']}") from exc

    if not isinstance(data["event_id"], str) or not data["event_id"]:
        raise ValueError("event_id must be a non-empty string")

    if not isinstance(data["timestamp"], str) or not data["timestamp"]:
        raise ValueError("timestamp must be a non-empty ISO string")

    if not isinstance(data["payload"], dict):
        raise ValueError("payload must be a dictionary")

    missing = REQUIRED_PAYLOAD_KEYS[topic] - set(data["payload"])
    if missing:
        raise ValueError(f"payload missing required keys for {topic.value}: {sorted(missing)}")


def make_event(topic: Topic, payload: dict[str, Any], event_id: str | None = None) -> Event:
    if event_id is None:
        return Event(topic=topic, payload=payload)
    return Event(topic=topic, payload=payload, event_id=event_id)
