"""
Contains Kafka simple consumer
"""
from typing import List, Optional
from confluent_kafka import Consumer, OFFSET_BEGINNING, TopicPartition, Message
from app.infra.logger import log as logging
from . import KafkaConsumer


class KafkaSimpleConsumer(KafkaConsumer):
    def consume(self, timeout: Optional[float] = 1.0) -> Optional[Message]:
        try:
            message = self._consumer.poll(timeout=timeout)
            self._last_record = message
            return message
        except Exception as exc:
            logging.error("failed to consume messages", exc)
            raise exc

    @staticmethod
    def reset_offset(consumer: Consumer, partitions: List[TopicPartition]):
        """
        Callback to reset the offset on a consumer
        Args:
            consumer: Consumer application
            partitions: list of topic partitions
        """
        logging.warning(f"Resetting offset on consumer for partitions: {partitions} ...")
        for p in partitions:
            p.offset = OFFSET_BEGINNING
        consumer.assign(partitions)
