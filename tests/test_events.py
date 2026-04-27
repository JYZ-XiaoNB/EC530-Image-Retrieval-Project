import unittest

from src.image_retrieval_system.events import Event, Topic, validate_event_dict


class EventContractTest(unittest.TestCase):
    def test_valid_event_contains_required_contract_fields(self):
        event = Event(
            topic=Topic.IMAGE_SUBMITTED,
            event_id="evt_1042",
            timestamp="2026-04-07T14:33:00Z",
            payload={"image_id": "img_1042", "path": "images/street_1042.jpg", "source": "camera_A"},
        )

        validate_event_dict(event.to_dict())

    def test_missing_payload_key_is_rejected(self):
        event = {
            "type": "publish",
            "topic": "image.submitted",
            "event_id": "evt_bad",
            "timestamp": "2026-04-07T14:33:00Z",
            "payload": {"image_id": "img_1042"},
        }

        with self.assertRaises(ValueError):
            validate_event_dict(event)

    def test_unknown_topic_is_rejected(self):
        event = {
            "type": "publish",
            "topic": "bad.topic",
            "event_id": "evt_bad",
            "timestamp": "2026-04-07T14:33:00Z",
            "payload": {},
        }

        with self.assertRaises(ValueError):
            validate_event_dict(event)


if __name__ == "__main__":
    unittest.main()
