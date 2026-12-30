import unittest
from unittest.mock import Mock, patch
import pytest
from app.infra.broker.kafka.config import KafkaConsumerConfig
from app.infra.broker.kafka.consumers.proto_consumer import KafkaProtoConsumer
from app.infra.broker.kafka.deserializers.protobuf_deserializer import KafkaProtobufDeserializer


@pytest.mark.unit
class KafkaProtoConsumerTestCases(unittest.TestCase):

    def setUp(self) -> None:
        patcher = patch("app.infra.broker.kafka.consumers.Consumer")
        self.mock_consumer_cls = patcher.start()
        self.addCleanup(patcher.stop)
        self.mock_consumer = self.mock_consumer_cls.return_value

        self.mock_deserializer = Mock(spec=KafkaProtobufDeserializer)
        config = KafkaConsumerConfig(bootstrap_servers="localhost:9092", topic="topic", group_id="group")
        self.consumer = KafkaProtoConsumer(params=config, deserializer=self.mock_deserializer)

    def test_auto_commit_is_disabled(self):
        conf = self.mock_consumer_cls.call_args.args[0]
        self.assertIs(False, conf["enable.auto.commit"])

    def test_commit_commits_the_polled_kafka_record_not_the_deserialized_event(self):
        record = Mock()
        event = Mock()
        self.mock_consumer.poll.return_value = record
        self.mock_deserializer.deserialize_message.return_value = event

        self.assertIs(event, self.consumer.consume())
        self.consumer.commit()

        self.mock_consumer.commit.assert_called_once_with(message=record, asynchronous=False)

    def test_commit_async_commits_the_polled_record_asynchronously(self):
        record = Mock()
        self.mock_consumer.poll.return_value = record

        self.consumer.consume()
        self.consumer.commit_async()

        self.mock_consumer.commit.assert_called_once_with(message=record, asynchronous=True)

    def test_commit_does_nothing_when_nothing_was_polled(self):
        self.mock_consumer.poll.return_value = None

        self.consumer.consume()

        self.assertIsNone(self.consumer.commit())
        self.mock_consumer.commit.assert_not_called()


if __name__ == "__main__":
    unittest.main()
