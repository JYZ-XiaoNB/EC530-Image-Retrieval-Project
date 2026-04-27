# Message Contracts

## Shared Envelope

All messages use the same envelope:

```json
{
  "type": "publish",
  "topic": "topic.name",
  "event_id": "evt_unique_id",
  "timestamp": "2026-04-07T14:33:00Z",
  "payload": {}
}
```

## `image.submitted`

```json
{
  "image_id": "img_1042",
  "path": "images/street_1042.jpg",
  "source": "camera_A"
}
```

## `inference.completed`

```json
{
  "image_id": "img_1042",
  "path": "images/street_1042.jpg",
  "source": "camera_A",
  "model_version": "simulated-detector-v1",
  "objects": [
    {"label": "car", "bbox": [12, 44, 188, 200], "conf": 0.93}
  ]
}
```

## `annotation.stored`

```json
{
  "image_id": "img_1042"
}
```

## `embedding.created`

```json
{
  "image_id": "img_1042",
  "embedding": [0.12, 0.44, 0.91, 0.31]
}
```

## `annotation.corrected`

```json
{
  "image_id": "img_1042",
  "corrections": {
    "note": "car -> truck on second pass"
  }
}
```

## `query.submitted`

```json
{
  "query_id": "qry_123",
  "query_type": "text",
  "value": "street car",
  "top_k": 5
}
```

## `query.completed`

```json
{
  "query_id": "qry_123",
  "results": [
    {"image_id": "img_1042", "score": 0.91}
  ]
}
```
