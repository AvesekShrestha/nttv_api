from pydantic import ValidationError

from notification.application.shared.event_handler_interface import IEventHandler
from notification.application.shared.id_generator_interface import IIdGenerator
from notification.domain.events.kafka_event import KafkaEvent
from notification.domain.events.ticket.ticket_created_event import TicketCreatedEvent

from notification.application.exceptions.kafka_event_exception import (
    MissingRequiredAttributeException,
)
from notification.application.interfaces.notification_repository_interface import (
    INotificationRepository,
)
from notification.application.shared.ticket_client_interface import ITicketClient

from notification.domain.notification.notification_aggregate import NotificationAggregate
from notification.domain.notification.notification_type import NotificationType


class TicketCreatedHandler(IEventHandler):

    def __init__(
        self,
        id_generator: IIdGenerator,
        notification_repository: INotificationRepository,
    ):
        self._id_generator = id_generator
        self._notification_repository = notification_repository

    @property
    def event_type(self) -> str:
        return "ticket.created"

    async def handle(self, event: KafkaEvent[dict]) -> None:

        try:
            payload = TicketCreatedEvent.model_validate(event.data)

        except ValidationError as e:
            raise MissingRequiredAttributeException(
                f"Required attribute is missing or null in ticket.created event: {e}"
            ) from e

        notification = NotificationAggregate.create(
            id=self._id_generator.generate_random_id(),
            user_id=payload.created_by,
            title="Ticket Created Successfully",
            message=(
                f"Your ticket has been created successfully. "
                f"Ticket ID: {payload.ticket_id}, "
                f"Priority: {payload.priority}."
                f"Categroy ID : {payload.category_id}"
            ),
            notification_type=NotificationType.TICKET_CREATED,
            reference_id=payload.ticket_id,
        )

        await self._notification_repository.save(notification)
