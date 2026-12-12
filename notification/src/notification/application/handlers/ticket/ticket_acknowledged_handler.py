from pydantic import ValidationError

from notification.application.shared.event_handler_interface import IEventHandler
from notification.application.shared.id_generator_interface import IIdGenerator
from notification.application.exceptions.kafka_event_exception import (
    MissingRequiredAttributeException,
)
from notification.application.interfaces.notification_repository_interface import (
    INotificationRepository,
)

from notification.domain.events.kafka_event import KafkaEvent
from notification.domain.events.ticket.ticket_acknowledged_event import (
    TicketAcknowledgedEvent,
)
from notification.domain.notification.notification_aggregate import (
    NotificationAggregate,
)
from notification.domain.notification.notification_type import NotificationType


class TicketAcknowledgedHandler(IEventHandler):

    def __init__(
        self,
        id_generator: IIdGenerator,
        notification_repository: INotificationRepository,
    ):
        self._id_generator = id_generator
        self._notification_repository = notification_repository

    @property
    def event_type(self) -> str:
        return "ticket.acknowledged"

    async def handle(self, event: KafkaEvent[dict]) -> None:

        try:
            payload = TicketAcknowledgedEvent.model_validate(event.data)

        except ValidationError as e:
            raise MissingRequiredAttributeException(
                f"Required attribute is missing or null in ticket.acknowledged event: {e}"
            ) from e

        notification = NotificationAggregate.create(
            id=self._id_generator.generate_random_id(),
            user_id=payload.agent_id,
            title="Ticket Acknowledged",
            message=(
                f"Ticket {payload.ticket_id} has been acknowledged "
                f"by agent {payload.agent_id}."
            ),
            notification_type=NotificationType.TICKET_ACKNOWLEDGED,
            reference_id=payload.ticket_id,
        )

        await self._notification_repository.save(notification)
