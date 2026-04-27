# Architecture

## Goal

The system receives image events, simulates object annotations, stores variable nested annotations as documents, creates embeddings, indexes vectors, and supports top-k retrieval.

## Component Responsibilities

| Component | Responsibility | Owns Data |
| --- | --- | --- |
| CLI Service | User command interface for upload and search | No database ownership |
| Upload Service | Validates upload command and publishes `image.submitted` | Upload request metadata only |
| Inference Service | Simulates object detection and publishes `inference.completed` | Processed event IDs |
| Document DB Service | Stores JSON-like annotation documents | Annotation documents |
| Embedding Service | Creates deterministic embeddings from processed images | Processed event IDs |
| Vector Index Service | Stores and searches vectors | Vector index |
| Event Generator | Creates deterministic and replayable test events | No persistent state |
| Broker | Decouples publishers and subscribers | Delivery metadata only |

## Event Flow

```mermaid
flowchart LR
  CLI["CLI/API"] --> Upload["Upload Service"]
  Upload -->|"image.submitted"| Broker["Broker / Redis Topics"]
  Broker --> Inference["Inference Service"]
  Inference -->|"inference.completed"| Broker
  Broker --> Document["Document DB Service"]
  Document -->|"annotation.stored"| Broker
  Broker --> Embedding["Embedding Service"]
  Embedding -->|"embedding.created"| Broker
  Broker --> Vector["Vector Index Service"]
  Query["Query Service"] -->|"query.submitted"| Broker
  Query --> Vector
  Query -->|"query.completed"| Broker
```

## Ordering

The required processing order for a normal image is:

1. `image.submitted`
2. `inference.completed`
3. `annotation.stored`
4. `embedding.created`

Queries may happen at any time. If a query happens before indexing completes, the result reflects the current processed state. The system is eventually consistent: after delayed events are delivered and subscribers recover, document and vector state converge.

## Data Ownership

Only the Document DB Service owns annotation documents. Only the Vector Index Service owns the vector index. Other services communicate through events or service APIs.
