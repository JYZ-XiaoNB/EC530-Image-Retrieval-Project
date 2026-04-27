# Testing Strategy

## Unit Tests

The tests use `unittest` and `InMemoryBroker` so they run without Redis, MongoDB, FAISS, or an AI model.

Run:

```bash
python -m unittest discover -s tests
```

## Guarantees Tested

| Guarantee | Test Coverage |
| --- | --- |
| Idempotency | Duplicate inference events do not duplicate documents. |
| Robustness | Invalid or incomplete events raise validation errors. |
| Eventual consistency | Delayed events can be flushed after simulated downtime. |
| Accurate queries | Query service returns current vector index results. |
| Deterministic replay | Same seed creates the same event sequence. |

## Failure Modes

- Duplicate messages: publish the same event twice.
- Dropped messages: omit an event from replay data and verify no fake state appears.
- Delayed delivery: mark a topic offline, publish events, restore it, and flush.
- Subscriber downtime: same mechanism as delayed delivery.
- Malformed messages: missing required fields or unknown topics.

## Mocking Strategy

`InMemoryBroker` acts as a mock broker. It records all published events, supports subscribers, and exposes delayed-event controls. This makes event contracts testable without network dependencies.
