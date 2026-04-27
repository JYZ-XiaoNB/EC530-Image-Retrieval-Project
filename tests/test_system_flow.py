import unittest

from src.image_retrieval_system.events import Event, Topic
from src.image_retrieval_system.services import build_local_system


class SystemFlowTest(unittest.TestCase):
    def test_upload_pipeline_stores_annotation_and_vector(self):
        upload, query, store, index, _broker = build_local_system()

        upload.submit_image("img_1042", "images/street_1042.jpg", "camera_A")

        document = store.get("img_1042")
        self.assertIsNotNone(document)
        self.assertEqual(document["objects"][0]["label"], "car")
        self.assertIn("img_1042", index.vectors)
        self.assertGreaterEqual(len(query.search_by_image("img_1042", top_k=1)), 1)

    def test_duplicate_inference_event_does_not_duplicate_state(self):
        _upload, _query, store, _index, broker = build_local_system()
        event = Event(
            topic=Topic.INFERENCE_COMPLETED,
            event_id="evt_duplicate",
            timestamp="2026-04-07T14:33:00Z",
            payload={
                "image_id": "img_2000",
                "path": "images/car_2000.jpg",
                "source": "camera_A",
                "model_version": "simulated-detector-v1",
                "objects": [{"label": "car", "bbox": [1, 2, 3, 4], "conf": 0.9}],
            },
        )

        broker.publish(event)
        broker.publish(event)

        self.assertEqual(len(store.documents), 1)
        self.assertEqual(len(store.processed_events), 1)

    def test_text_query_publishes_query_events(self):
        upload, query, _store, _index, broker = build_local_system()
        upload.submit_image("img_1042", "images/street_1042.jpg", "camera_A")

        results = query.search_by_text("street car", top_k=1)

        self.assertEqual(len(results), 1)
        topics = [item.event.topic for item in broker.published]
        self.assertIn(Topic.QUERY_SUBMITTED, topics)
        self.assertIn(Topic.QUERY_COMPLETED, topics)


if __name__ == "__main__":
    unittest.main()
