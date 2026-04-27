# Submission Report

## Project Title

Event-Driven Image Annotation and Retrieval System

## Summary

This project implements an event-driven image annotation and retrieval architecture. The system accepts image submissions, simulates object detection, stores annotations as JSON-like documents, creates deterministic embeddings, indexes them, and supports top-k retrieval by text or image.

The main engineering focus is modular design, pub-sub messaging, testability, idempotency, and service-owned data.

## Services

| Service | Input | Output |
| --- | --- | --- |
| Upload Service | CLI upload command | `image.submitted` |
| Inference Service | `image.submitted` | `inference.completed` |
| Document DB Service | `inference.completed`, `annotation.corrected` | `annotation.stored` |
| Embedding Service | `annotation.stored` | `embedding.created` |
| Vector Index Service | `embedding.created` | Updated vector index |
| Query Service | CLI query command | `query.submitted`, `query.completed` |

## Data Stores

The Document DB Service owns annotation records. Records contain nested object annotations, review status, notes, history, and model version.

Example:

```json
{
  "image_id": "img_1042",
  "path": "images/street_1042.jpg",
  "source": "camera_A",
  "objects": [
    {"label": "car", "bbox": [20, 30, 100, 140], "conf": 0.91},
    {"label": "person", "bbox": [50, 60, 130, 170], "conf": 0.87}
  ],
  "model_version": "simulated-detector-v1",
  "review": {"status": "auto", "notes": []},
  "history": ["annotation.stored"]
}
```

The Vector Index Service owns embeddings and top-k search.

## Pub-Sub Topics

- `image.submitted`
- `inference.completed`
- `annotation.stored`
- `embedding.created`
- `annotation.corrected`
- `query.submitted`
- `query.completed`

## System Guarantees

Idempotency: services track processed `event_id` values and ignore duplicates.

Robustness: event validation rejects malformed events before processing.

Eventual consistency: delayed events can be replayed or flushed after subscriber downtime.

Accurate queries: query results reflect the currently indexed processed state.

## Testing Evidence

The test suite contains 9 unit tests:

- Event schema validation
- Unknown topic rejection
- Missing payload rejection
- Deterministic event generation
- Replay publishing
- Subscriber downtime and delayed delivery
- End-to-end upload pipeline
- Duplicate event idempotency
- Query event publication

Run command:

```bash
python -m unittest discover -s tests
```

Expected result:

```text
Ran 9 tests
OK
```

## Future Production Replacements

The current code is intentionally portable and deterministic. In production:

- `InMemoryBroker` can be replaced by Redis Pub/Sub.
- `DocumentAnnotationStore` can be replaced by MongoDB or another document database.
- `VectorIndex` can be replaced by FAISS or a managed vector database.
- `simulated_objects_for_path` can be replaced by an actual image inference model.

The service boundaries and event contracts remain the same.
