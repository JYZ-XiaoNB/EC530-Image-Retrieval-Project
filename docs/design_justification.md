# Design Justification

## Why Event-Driven?

Image submission, inference, annotation storage, embedding, and indexing do not need to happen in one blocking request. Pub-sub lets each service do one job and publish the next fact when it is done.

## Why Document DB?

Image annotations are variable and nested:

- Each image can contain a different number of detected objects.
- Objects include nested fields such as labels, bounding boxes, confidence, and reviewer notes.
- Corrections and model versions add evolving fields over time.

A document model stores this JSON-like data naturally. A fixed relational schema would either require many joins or frequent migrations as annotation shape changes.

## Why Vector Index?

Metadata search can answer exact questions such as "label is car." Vector search can answer similarity questions such as "images close to this topic" or "top-k images similar to this image." The current implementation uses deterministic vectors for testability, but the service boundary can be replaced with FAISS.

## Why Simulated AI?

The assignment asks students to focus on architecture rather than model training. The inference service returns deterministic labels based on the image path. This keeps tests stable and avoids hiding architecture problems behind model complexity.

## Idempotency

Services track processed `event_id` values. If a duplicate event arrives, the service ignores it. This prevents duplicate documents and repeated vector writes.

## Eventual Consistency

The document store and vector index may be temporarily incomplete if a subscriber is down or messages are delayed. After delivery resumes, services process pending events and converge.
