import asyncio
import logging

from notification.application.shared.application_exception import ApplicationException
from notification.domain.events.kafka_event import KafkaEvent
from notification.application.notification_event.notification_event_service_interface import (
    INotificationEventService,
)
from notification.application.dispatcher.dispatcher import EventDispatcher
from notification.application.shared.unit_of_work_interface import IUnitOfWork
from notification.domain.shared.domain_exception import DomainException

logger = logging.getLogger(__name__)


class EventProcessor:

    def __init__(
        self,
        notification_event_service: INotificationEventService,
        event_dispatcher: EventDispatcher,
        unit_of_work: IUnitOfWork,
        batch_size: int = 10,
        polling_interval: float = 2.0,
    ):
        self._notification_event_service = notification_event_service
        self._event_dispatcher = event_dispatcher
        self._batch_size = batch_size
        self._polling_interval = polling_interval
        self._running = False
        self.unit_of_work = unit_of_work

    async def start(self):
        self._running = True

        logger.info("Analytics event processor started")

        try:
            while self._running:

                events = await self._notification_event_service.claim_pending_events(
                    limit=self._batch_size
                )

                if not events:
                    await asyncio.sleep(self._polling_interval)
                    continue

                for stored_event in events:

                    if not self._running:
                        break

                    await self._process_event(stored_event)

                    await self.unit_of_work.commit()

        except (ApplicationException, DomainException) as e:
            logger.exception(e.message)

        except Exception:
            logger.exception("Unexpected error in analytics event processor")

        finally:
            logger.info("Analytics event processor stopped")

    def stop(self):
        self._running = False

    async def _process_event(self, stored_event):

        try:
            event = KafkaEvent.model_validate(stored_event.payload)

            await self._event_dispatcher.dispatch(event)

            await self._notification_event_service.mark_as_processed(
                event_id=stored_event.event_id
            )

            logger.info(
                "Successfully processed event: %s",
                stored_event.event_id,
            )

        except (ApplicationException, DomainException) as error:

            logger.exception(
                "Application/domain error processing event: %s",
                stored_event.event_id,
            )

            await self.unit_of_work.rollback()

            await self._mark_event_failed(
                event_id=stored_event.event_id,
                error=error.message,
            )


        except Exception as error:

            logger.exception(
                "Failed to process event: %s",
                stored_event.event_id,
            )

            # Roll back the failed projection transaction.
            await self.unit_of_work.rollback()

            # Mark the event as failed in a clean transaction.
            await self._mark_event_failed(
                event_id=stored_event.event_id,
                error=str(error),
            )

    async def _mark_event_failed(
        self,
        event_id: str,
        error: str,
    ) -> None:

        try:
            await self._notification_event_service.mark_as_failed(
                event_id=event_id,
                error=error,
            )

            logger.warning(
                "Event marked as FAILED: %s | Error: %s",
                event_id,
                error,
            )

        except Exception:
            logger.exception(
                "Could not mark event as FAILED: %s",
                event_id,
            )

            await self.unit_of_work.rollback()

            raise
