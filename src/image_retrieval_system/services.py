from __future__ import annotations

import hashlib
from dataclasses import dataclass, field
from typing import Any

from .broker import Broker
from .events import Event, Topic, make_event
from .stores import DocumentAnnotationStore
from .vector_index import VectorIndex


def deterministic_embedding(text: str, dimensions: int = 8) -> list[float]:
    digest = hashlib.sha256(text.encode("utf-8")).digest()
    return [round(digest[i] / 255.0, 6) for i in range(dimensions)]


def simulated_objects_for_path(path: str) -> list[dict[str, Any]]:
    lower = path.lower()
    if "street" in lower or "car" in lower:
        labels = ["car", "person"]
    elif "cat" in lower:
        labels = ["cat", "costume"]
    elif "hospital" in lower:
        labels = ["building", "ambulance"]
    else:
        labels = ["object"]

    objects = []
    for index, label in enumerate(labels):
        offset = 20 + index * 30
        objects.append(
            {
                "label": label,
                "bbox": [offset, offset + 10, offset + 80, offset + 120],
                "conf": round(0.91 - index * 0.04, 2),
            }
        )
    return objects


@dataclass
class UploadService:
    broker: Broker

    def submit_image(self, image_id: str, path: str, source: str = "cli") -> Event:
        event = make_event(
            Topic.IMAGE_SUBMITTED,
            {"image_id": image_id, "path": path, "source": source},
        )
        self.broker.publish(event)
        return event


@dataclass
class InferenceService:
    broker: Broker
    model_version: str = "simulated-detector-v1"
    processed_events: set[str] = field(default_factory=set)

    def register(self) -> None:
        self.broker.subscribe(Topic.IMAGE_SUBMITTED, self.handle_image_submitted)

    def handle_image_submitted(self, event: Event) -> None:
        if event.event_id in self.processed_events:
            return

        payload = event.payload
        completed = make_event(
            Topic.INFERENCE_COMPLETED,
            {
                "image_id": payload["image_id"],
                "path": payload["path"],
                "source": payload["source"],
                "model_version": self.model_version,
                "objects": simulated_objects_for_path(payload["path"]),
            },
        )
        self.processed_events.add(event.event_id)
        self.broker.publish(completed)


@dataclass
class DocumentDBService:
    broker: Broker
    store: DocumentAnnotationStore

    def register(self) -> None:
        self.broker.subscribe(Topic.INFERENCE_COMPLETED, self.handle_inference_completed)
        self.broker.subscribe(Topic.ANNOTATION_CORRECTED, self.handle_annotation_corrected)

    def handle_inference_completed(self, event: Event) -> None:
        payload = event.payload
        annotation = {
            "image_id": payload["image_id"],
            "path": payload.get("path"),
            "source": payload.get("source"),
            "objects": payload["objects"],
            "model_version": payload["model_version"],
            "review": {"status": "auto", "notes": []},
        }
        changed = self.store.store_annotation(event.event_id, annotation)
        if changed:
            self.broker.publish(make_event(Topic.ANNOTATION_STORED, {"image_id": payload["image_id"]}))

    def handle_annotation_corrected(self, event: Event) -> None:
        self.store.correct_annotation(
            event.event_id,
            event.payload["image_id"],
            event.payload["corrections"],
        )


@dataclass
class EmbeddingService:
    broker: Broker
    processed_events: set[str] = field(default_factory=set)

    def register(self) -> None:
        self.broker.subscribe(Topic.ANNOTATION_STORED, self.handle_annotation_stored)

    def handle_annotation_stored(self, event: Event) -> None:
        if event.event_id in self.processed_events:
            return
        image_id = event.payload["image_id"]
        embedding = deterministic_embedding(image_id)
        self.processed_events.add(event.event_id)
        self.broker.publish(make_event(Topic.EMBEDDING_CREATED, {"image_id": image_id, "embedding": embedding}))


@dataclass
class VectorIndexService:
    broker: Broker
    index: VectorIndex

    def register(self) -> None:
        self.broker.subscribe(Topic.EMBEDDING_CREATED, self.handle_embedding_created)

    def handle_embedding_created(self, event: Event) -> None:
        self.index.upsert(
            event.event_id,
            event.payload["image_id"],
            event.payload["embedding"],
        )


@dataclass
class QueryService:
    broker: Broker
    index: VectorIndex

    def search_by_text(self, text: str, top_k: int = 5) -> list[dict[str, float | str]]:
        query_event = make_event(
            Topic.QUERY_SUBMITTED,
            {"query_id": f"qry_{hashlib.md5(text.encode('utf-8')).hexdigest()[:8]}", "query_type": "text", "value": text, "top_k": top_k},
        )
        self.broker.publish(query_event)
        results = self.index.search(deterministic_embedding(text), top_k)
        self.broker.publish(make_event(Topic.QUERY_COMPLETED, {"query_id": query_event.payload["query_id"], "results": results}))
        return results

    def search_by_image(self, image_id: str, top_k: int = 5) -> list[dict[str, float | str]]:
        query_event = make_event(
            Topic.QUERY_SUBMITTED,
            {"query_id": f"qry_{image_id}", "query_type": "image", "value": image_id, "top_k": top_k},
        )
        self.broker.publish(query_event)
        vector = self.index.get(image_id)
        if vector is None:
            results: list[dict[str, float | str]] = []
        else:
            results = self.index.search(vector, top_k)
        self.broker.publish(make_event(Topic.QUERY_COMPLETED, {"query_id": query_event.payload["query_id"], "results": results}))
        return results


def build_local_system() -> tuple[UploadService, QueryService, DocumentAnnotationStore, VectorIndex, Broker]:
    from .broker import InMemoryBroker

    broker = InMemoryBroker()
    store = DocumentAnnotationStore()
    index = VectorIndex()

    inference = InferenceService(broker)
    document = DocumentDBService(broker, store)
    embedding = EmbeddingService(broker)
    vector = VectorIndexService(broker, index)

    inference.register()
    document.register()
    embedding.register()
    vector.register()

    return UploadService(broker), QueryService(broker, index), store, index, broker
