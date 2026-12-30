"""
Contains abstract kafka consumer that can be subclasses by consumer classes
"""
from typing import Optional, List, Any
import socket
from abc import abstractmethod, ABCMeta
from confluent_kafka import Consumer, OFFSET_BEGINNING, TopicPartition, Message
from app.infra.logger import log as logger
from ..config import KafkaConsumerConfig


class KafkaConsumer(metaclass=ABCMeta):
    """
    Abstract Kafka consumer
    """

    def __init__(self, config: KafkaConsumerConfig):
        """
        Initializes a Kafka Consumer
        Args:
            config (KafkaConsumerConfig): kafka consumer config
        """
        security_config = config.security
        self.conf = {
            "bootstrap.servers": config.bootstrap_servers,
            "group.id": config.group_id,
            "client.id": config.client_id or socket.gethostname(),
            'auto.offset.reset': config.auto_offset_reset,
            # offsets are committed explicitly with commit() once a message has been processed
            "enable.auto.commit": False,
        }
        # last record polled from the broker, committed by commit() when no message is given
        self._last_record: Optional[Message] = None

        if security_config:
            if security_config.security_protocol:
                self.conf["security.protocol"] = security_config.security_protocol
            if security_config.sasl_password and security_config.sasl_mechanisms and security_config.sasl_username:
                self.conf["sasl.mechanisms"] = security_config.sasl_mechanisms
                self.conf["sasl.username"] = security_config.sasl_password
                self.conf["sasl.password"] = security_config.sasl_password
        self._consumer = Consumer(self.conf)
        self._consumer.subscribe(topics=config.topics)

    @abstractmethod
    def consume(self, timeout: Optional[float] = 1.0) -> Optional[Any]:
        """
        Consumes a message to a topic on the cluster
        Args:
            timeout (float): when to timeout consuming messages, defaults to 1.0
        Returns:
            message (Message): Kafka Message
        """
        raise NotImplementedError("Not Yet Implemented")

    def commit(self, message: Optional[Message] = None, asynchronous: bool = False) -> Optional[List[TopicPartition]]:
        """
        Convenience method to commit a message once done processing
        Args:
            message (Optional[Message]): Kafka record to commit. Defaults to the last record polled by this consumer
            asynchronous (bool): If true, asynchronously commit, returning None immediately. If False, the commit()
                call will block until the commit succeeds or fails and the committed offsets will be returned (on
                success). Note that specific partitions may have failed and the .err field of each partition should be
                checked for success.

        Returns:
            List of topic + partitions + offsets to commit.
        Raises:
            KafkaError if there is a failure or RuntimeException if called on a closed consumer
        """
        message = message or self._last_record
        if message is None:
            return None
        try:
            return self._consumer.commit(message=message, asynchronous=asynchronous)
        except Exception as exc:
            logger.error(f"{self.name}> Failed to commit message {message}. {exc}")
            raise exc

    def commit_async(self, message: Optional[Message] = None) -> None:
        """
        Convenience method to asynchronously commit a message once done processing
        Args:
            message: Kafka record to commit. Defaults to the last record polled by this consumer

        Returns:
            None
        """
        try:
            return self.commit(message, asynchronous=True)
        except Exception as exc:
            logger.error(f"{self.name}> Failed to asynchronously commit message {message}. {exc}")
            raise exc

    def close(self):
        """
        Closes this consumer's connection to broker
        Returns: None
        """
        try:
            self._consumer.close()
        except Exception as exc:
            logger.error(f"{self.name}> Failed to close consumer", exc)
            raise exc

    @staticmethod
    def reset_offset(consumer: Consumer, partitions: List[TopicPartition]):
        """
        Callback to reset the offset on a consumer
        Args:
            consumer: Consumer application
            partitions: list of topic partitions
        """
        logger.warning(f"{__name__} Resetting offset on consumer for partitions: {partitions} ...")
        for p in partitions:
            p.offset = OFFSET_BEGINNING
        consumer.assign(partitions)

    @property
    def name(self):
        """
        Name of consumer
        Returns: Name of class
        """
        return self.__class__.__name__
