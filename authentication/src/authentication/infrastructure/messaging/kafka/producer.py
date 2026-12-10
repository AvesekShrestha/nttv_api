import socket

from confluent_kafka.aio import AIOProducer

from authentication.application.events.kafka_event import KafkaEvent
from authentication.application.shared.producer_interface import IProducer

from authentication.config import settings


class KafkaProducer(IProducer):
    def __init__(self) -> None:
        config = {
            "bootstrap.servers": settings.BOOTSTRAP_SERVER,
            "client.id": socket.gethostname(),
            "acks": "all",
        }

        self.producer = AIOProducer(config)

    async def produce(self, event: KafkaEvent) -> None:
        delivery_future = await self.producer.produce(
            topic="auth.events",
            key=event.key,
            value=event.model_dump_json(),
        )

        # Wait for Kafka to confirm delivery.
        # Raises an exception if delivery fails.
        message = await delivery_future

        print(
            f"Event published successfully: "
            f"{message.topic()} [{message.partition()}] "
            f"offset={message.offset()}"
        )

    async def close(self) -> None:
        await self.producer.close()
