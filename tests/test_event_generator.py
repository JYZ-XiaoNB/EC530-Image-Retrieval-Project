import unittest

from src.image_retrieval_system.broker import InMemoryBroker
from src.image_retrieval_system.events import Event, Topic
from src.image_retrieval_system.generator import EventGenerator


class EventGeneratorTest(unittest.TestCase):
    def test_deterministic_mode_repeats_same_sequence(self):
        broker = InMemoryBroker()
        first = EventGenerator(broker, seed=42).generate_image_submissions(3)
        second = EventGenerator(broker, seed=42).generate_image_submissions(3)

        self.assertEqual([event.to_dict() for event in first], [event.to_dict() for event in second])

    def test_replay_publishes_sample_dataset(self):
        broker = InMemoryBroker()
        sample = Event(
            topic=Topic.IMAGE_SUBMITTED,
            event_id="evt_replay_1",
            timestamp="2026-04-07T14:33:00Z",
            payload={"image_id": "img_1", "path": "images/street_1.jpg", "source": "camera_A"},
        ).to_dict()

        replayed = EventGenerator(broker).replay([sample])

        self.assertEqual(len(replayed), 1)
        self.assertEqual(len(broker.published), 1)
        self.assertEqual(broker.published[0].event.event_id, "evt_replay_1")

    def test_subscriber_downtime_delays_delivery(self):
        broker = InMemoryBroker()
        delivered = []
        broker.subscribe(Topic.IMAGE_SUBMITTED, delivered.append)
        broker.set_topic_offline(Topic.IMAGE_SUBMITTED, True)

        EventGenerator(broker).publish_generated(1)
        self.assertEqual(delivered, [])

        broker.set_topic_offline(Topic.IMAGE_SUBMITTED, False)
        broker.flush_delayed()
        self.assertEqual(len(delivered), 1)


if __name__ == "__main__":
    unittest.main()
