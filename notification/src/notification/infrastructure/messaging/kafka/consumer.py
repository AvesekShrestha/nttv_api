import asyncio
import logging

from confluent_kafka import Consumer, KafkaError

from notification.application.notification_event.notification_event_service_interface import (
    INotificationEventService,
)
from notification.application.shared.unit_of_work_interface import (
    IUnitOfWork,
)
from notification.config.settings import settings
from notification.domain.events.kafka_event import KafkaEvent

logger = logging.getLogger(__name__)


class EventIngestion:

    def __init__(
        self,
        notification_event_service: INotificationEventService,
        unit_of_work: IUnitOfWork,
    ) -> None:

        self._notification_event_service = notification_event_service
        self._unit_of_work = unit_of_work

        self._consumer = Consumer(
            {
                "bootstrap.servers": settings.kafka_bootstrap_servers,
                "group.id": settings.kafka_group_id,
                "enable.auto.commit": False,
                "enable.auto.offset.store": False,
                "auto.offset.reset": "earliest",
            }
        )

        self._running = False

    async def start(self) -> None:

        self._running = True

        self._consumer.subscribe(["ticket.events", "auth.events"])

        logger.info("Notification Kafka ingestion worker started.")

        try:
            while self._running:

                message = await asyncio.to_thread(
                    self._consumer.poll,
                    1.0,
                )

                if message is None:
                    continue

                error = message.error()

                if error is not None:

                    if error.code() == KafkaError._PARTITION_EOF:
                        continue

                    raise RuntimeError(f"Kafka error: {error}")

                try:
                    await self._process_message(message)

                    # Commit the database transaction first.
                    await self._unit_of_work.commit()

                    # Commit the Kafka offset only after DB commit succeeds.
                    await asyncio.to_thread(
                        self._consumer.commit,
                        message=message,
                        asynchronous=False,
                    )

                except Exception:
                    logger.exception(
                        "Failed to ingest Kafka event. "
                        "Topic=%s Partition=%s Offset=%s",
                        message.topic(),
                        message.partition(),
                        message.offset(),
                    )

                    try:
                        await self._unit_of_work.rollback()
                    except Exception:
                        logger.exception(
                            "Failed to rollback ingestion transaction."
                        )

                    # Do not commit the Kafka offset.
                    # The event can be consumed again.
                    raise

        finally:
            await asyncio.to_thread(self._consumer.close)
            logger.info("Analytics Kafka ingestion worker stopped.")

    async def _process_message(self, message) -> None:

        payload = message.value()

        if payload is None:
            raise ValueError("Kafka message payload is empty")

        event = KafkaEvent.model_validate_json(payload)

        logger.info(
            "Received event: %s | Event ID: %s",
            event.event_type,
            event.id,
        )

        await self._notification_event_service.register_event(
            event_id=event.id,
            event_type=event.event_type,
            payload=event.model_dump(mode="json"),
        )

        logger.info(
            "Successfully persisted event: %s | Event ID: %s",
            event.event_type,
            event.id,
        )

    def stop(self) -> None:
        self._running = False
