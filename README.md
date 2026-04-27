# Event-Driven Image Annotation and Retrieval System

Boston University EC530 Project 2 submission package.

This project implements a modular, event-driven image annotation and retrieval system. It focuses on architecture, pub-sub messaging, testability, document-style annotation storage, and embedding-based retrieval. It intentionally simulates AI inference instead of training or implementing a model.

## What Is Included

- Phase 1 deliverables:
  - Project structure
  - Event and message definitions
  - Topic definitions
  - Publisher/subscriber map
  - Broker abstraction with in-memory and Redis-compatible adapters
  - Event generator with deterministic and replay modes
  - Unit tests for event contracts, idempotency, malformed events, replay, and failure modes
- Full system deliverables:
  - Upload/Image service
  - Inference service
  - Document DB service
  - Embedding service
  - Vector index service
  - Query service
  - CLI entry point
  - Architecture and design justification documents

## Architecture Rule

The CLI does not directly access the document store or vector index. It publishes commands/events and asks service-layer APIs for query operations. Database ownership stays inside services.

## Repository Layout

```text
src/image_retrieval_system/
  broker.py          Pub-sub interfaces, in-memory broker, optional Redis adapter
  cli.py             CLI for simulated uploads and queries
  demo.py            End-to-end demo runner
  events.py          Topics, event schema, validation
  generator.py       Deterministic and replay event generator
  services.py        Upload, inference, document, embedding, vector, query services
  stores.py          Document-style annotation store
  vector_index.py    Cosine top-k vector index
tests/
  test_events.py
  test_event_generator.py
  test_system_flow.py
docs/
  architecture.md
  phase1.md
  message_contracts.md
  testing_strategy.md
  design_justification.md
```

## Quick Start

Use Python 3.10 or newer.

```bash
python -m unittest discover -s tests
python -m src.image_retrieval_system.demo
```

Run the CLI:

```bash
python -m src.image_retrieval_system.cli upload images/street_1042.jpg --image-id img_1042
python -m src.image_retrieval_system.cli search-text "car near street" --top-k 3
python -m src.image_retrieval_system.cli search-image img_1042 --top-k 3
```

## Demo Visual Assets

For the architecture video, generated before/after PNGs are available in `demo_assets/`:

- `before_image_submitted.png`
- `after_annotation_stored.png`
- `before_after_comparison.png`

Regenerate them with:

```bash
python scripts/create_demo_assets.py
```

## Redis

The default tests use `InMemoryBroker` so they do not require a live Redis instance. The project includes a Redis adapter shape in `broker.py`. For a real deployment, set Redis connection data in `.env` or environment variables and instantiate `RedisBroker`.

Do not commit Redis passwords.

## Document Database

This submission uses `DocumentAnnotationStore`, an in-memory JSON-like document store, to keep the project portable. It models the same ownership and document shape that would map naturally to MongoDB, CouchDB, DynamoDB, or another document database.

## Vector Index

The default `VectorIndex` implements cosine top-k retrieval with standard Python. It is intentionally small and deterministic for unit tests. In production, this service boundary can be replaced with FAISS or a managed vector database without changing the upstream event contracts.

## Important Non-Goals

- No model training
- No custom ANN algorithm implementation
- No direct CLI-to-database access
- No synchronous all-in-one processing path

## Suggested Grading Checklist

- Architecture is modular and event-driven.
- Topics and schemas are explicit.
- Services own their own state.
- Tests cover valid events, malformed events, duplicate events, dropped/delayed events, subscriber downtime, and deterministic replay.
- README and docs justify document DB and vector index choices.
