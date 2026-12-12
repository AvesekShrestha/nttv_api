from pydantic import ValidationError

from notification.application.shared.event_handler_interface import IEventHandler
from notification.application.shared.id_generator_interface import IIdGenerator
from notification.application.shared.email_sender_interface import EmailSenderInterface
from notification.application.shared.organization_client_interface import IOrganizationClient
from notification.application.shared.ticket_client_interface import ITicketClient

from notification.application.exceptions.kafka_event_exception import (
    MissingRequiredAttributeException,
)

from notification.application.interfaces.notification_repository_interface import (
    INotificationRepository,
)

from notification.domain.events.kafka_event import KafkaEvent
from notification.domain.events.ticket.ticket_disptched_event import TicketDispatchedEvent

from notification.domain.notification.notification_aggregate import NotificationAggregate
from notification.domain.notification.notification_type import NotificationType

from src.notification.application.shared.user_response_dto import UserResponseDTO


class TicketDispatchedHandler(IEventHandler):

    def __init__(
        self,
        id_generator: IIdGenerator,
        email_sender: EmailSenderInterface,
        organization_client: IOrganizationClient,
        ticket_client: ITicketClient,
        notification_repository: INotificationRepository,
    ):
        self._id_generator = id_generator
        self._email_sender = email_sender
        self._organization_client = organization_client
        self._ticket_client = ticket_client
        self._notification_repository = notification_repository

    @property
    def event_type(self) -> str:
        return "ticket.dispatched"

    async def handle(self, event: KafkaEvent[dict]) -> None:

        try:
            payload = TicketDispatchedEvent.model_validate(event.data)

        except ValidationError as e:
            raise MissingRequiredAttributeException(
                f"Required attribute is missing or null in ticket.dispatched event: {e}"
            ) from e

        if not payload.responsible_agent_id:
            return

        # Fetch responsible agent details.
        user: UserResponseDTO = await self._organization_client.get_user_by_id(
            user_id=payload.responsible_agent_id
        )

        message = (
            f"Ticket {payload.ticket_id} has been dispatched to you. "
            f"Please review and acknowledge the ticket."
        )

        # Save notification.
        notification = NotificationAggregate.create(
            id=self._id_generator.generate_random_id(),
            user_id=payload.responsible_agent_id,
            title="Ticket Dispatched to You",
            message=message,
            notification_type=NotificationType.TICKET_ASSIGNED,
            reference_id=payload.ticket_id,
        )

        await self._notification_repository.save(notification)

        # Send email.
        await self._email_sender.send(
            to=user.email,
            subject="Ticket Dispatched to You",
            body=f"""
                Ticket Management System - Ticket Dispatched

                A ticket has been dispatched to you.

                Ticket Details
                --------------
                Ticket ID: {payload.ticket_id}

                Assignment Details
                ------------------
                Assignment ID: {payload.assignment_id}
                Assignment Type: {payload.assignment_type}
                Team ID: {payload.team_id}
                Primary Agent ID: {payload.primary_agent_id}
                Responsible Agent: {user.username}

                Action Required
                ---------------
                Please review and acknowledge this ticket.
            """
        )
