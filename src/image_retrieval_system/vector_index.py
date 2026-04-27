from __future__ import annotations

import math
from dataclasses import dataclass, field


def cosine_similarity(left: list[float], right: list[float]) -> float:
    if len(left) != len(right):
        raise ValueError("vectors must have the same dimension")
    dot = sum(a * b for a, b in zip(left, right))
    left_norm = math.sqrt(sum(a * a for a in left))
    right_norm = math.sqrt(sum(b * b for b in right))
    if left_norm == 0 or right_norm == 0:
        return 0.0
    return dot / (left_norm * right_norm)


@dataclass
class VectorIndex:
    vectors: dict[str, list[float]] = field(default_factory=dict)
    processed_events: set[str] = field(default_factory=set)

    def upsert(self, event_id: str, image_id: str, embedding: list[float]) -> bool:
        if event_id in self.processed_events:
            return False
        self.vectors[image_id] = list(embedding)
        self.processed_events.add(event_id)
        return True

    def get(self, image_id: str) -> list[float] | None:
        vector = self.vectors.get(image_id)
        return list(vector) if vector is not None else None

    def search(self, query_vector: list[float], top_k: int) -> list[dict[str, float | str]]:
        scored = [
            {"image_id": image_id, "score": cosine_similarity(query_vector, vector)}
            for image_id, vector in self.vectors.items()
        ]
        scored.sort(key=lambda item: item["score"], reverse=True)
        return scored[:top_k]
