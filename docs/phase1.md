# Phase 1 Deliverables

## Scope

Phase 1 focuses on project structure, event contracts, Redis-style topics, and testability. This phase proves that services can communicate through a pub-sub boundary without requiring a live AI model or database.

## Project Structure

```text
src/image_retrieval_system/
  events.py
  broker.py
  generator.py
  services.py
  stores.py
  vector_index.py
tests/
  test_events.py
  test_event_generator.py
  test_system_flow.py
docs/
```

## Topics

| Topic | Publisher | Subscribers | Purpose |
| --- | --- | --- | --- |
| `image.submitted` | Upload Service, Event Generator | Inference Service | A new image is ready for processing. |
| `inference.completed` | Inference Service | Document DB Service | Simulated object detection is complete. |
| `annotation.stored` | Document DB Service | Embedding Service | Annotation has been persisted. |
| `embedding.created` | Embedding Service | Vector Index Service | Image embedding is ready for indexing. |
| `annotation.corrected` | CLI/API or review service | Document DB Service | Human correction should update the document. |
| `query.submitted` | Query Service | Observability/logging workers | A query was requested. |
| `query.completed` | Query Service | CLI/API or observability workers | Query results are available. |

## Message Contract

Every event includes:

```json
{
  "type": "publish",
  "topic": "image.submitted",
  "event_id": "evt_1042",
  "timestamp": "2026-04-07T14:33:00Z",
  "payload": {
    "image_id": "img_1042",
    "path": "images/street_1042.jpg",
    "source": "camera_A"
  }
}
```

## Required Tests

- A valid event includes `topic`, `event_id`, `payload`, and `timestamp`.
- The event generator can run without a live broker by using `InMemoryBroker`.
- Duplicate events do not create duplicate database or index state.
- Malformed events are rejected with a clear error.
- Delayed delivery and subscriber downtime are simulated by broker controls.
- Replay mode can publish a saved sample dataset.

## Redis Plan

The code uses a `Broker` interface. Unit tests use `InMemoryBroker`; production can use `RedisBroker`. Redis topics map directly to topic strings such as `image.submitted` and `embedding.created`.
