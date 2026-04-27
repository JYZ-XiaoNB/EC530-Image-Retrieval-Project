from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any


@dataclass
class DocumentAnnotationStore:
    """JSON-like document store owned by the document DB service."""

    documents: dict[str, dict[str, Any]] = field(default_factory=dict)
    processed_events: set[str] = field(default_factory=set)

    def store_annotation(self, event_id: str, annotation: dict[str, Any]) -> bool:
        if event_id in self.processed_events:
            return False

        image_id = annotation["image_id"]
        current = self.documents.get(image_id, {"image_id": image_id, "history": []})
        merged = {**current, **deepcopy(annotation)}
        merged.setdefault("history", [])
        merged["history"] = list(dict.fromkeys([*current.get("history", []), "annotation.stored"]))
        self.documents[image_id] = merged
        self.processed_events.add(event_id)
        return True

    def correct_annotation(self, event_id: str, image_id: str, corrections: dict[str, Any]) -> bool:
        if event_id in self.processed_events:
            return False

        document = self.documents.setdefault(image_id, {"image_id": image_id, "history": []})
        review = document.setdefault("review", {"status": "pending", "notes": []})
        review["status"] = "corrected"
        review.setdefault("notes", []).append(corrections.get("note", "manual correction"))
        for key, value in corrections.items():
            if key != "note":
                document[key] = value
        document["history"].append("annotation.corrected")
        self.processed_events.add(event_id)
        return True

    def get(self, image_id: str) -> dict[str, Any] | None:
        document = self.documents.get(image_id)
        return deepcopy(document) if document is not None else None

    def all(self) -> list[dict[str, Any]]:
        return [deepcopy(value) for value in self.documents.values()]
