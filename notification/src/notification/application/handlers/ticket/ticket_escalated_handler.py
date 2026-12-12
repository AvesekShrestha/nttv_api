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
from notification.domain.events.ticket.ticket_forwarded_event import TicketForwardedEvent

from notification.domain.notification.notification_aggregate import NotificationAggregate
from notification.domain.notification.notification_type import NotificationType

from src.notification.application.shared.user_response_dto import UserResponseDTO
from src.notification.domain.events.ticket.ticket_escalated_event import TicketEscalatedEvent


class TicketEscalatedHandler(IEventHandler):

    def __init__(
        self,
        id_generator: IIdGenerator,
        email_sender: EmailSenderInterface,
        organization_client: IOrganizationClient,
        notification_repository: INotificationRepository,
    ):
        self._id_generator = id_generator
        self._email_sender = email_sender
        self._organization_client = organization_client
        self._notification_repository = notification_repository

    @property
    def event_type(self) -> str:
        return "ticket.escalated"

    async def handle(self, event: KafkaEvent[dict]) -> None:

        try:
            payload = TicketEscalatedEvent.model_validate(event.data)

        except ValidationError as e:
            raise MissingRequiredAttributeException(
                f"Required attribute is missing or null in ticket.escalated event: {e}"
            ) from e

        if not payload.new_agent_ids:
            return

        # Avoid duplicate notifications if an agent ID appears more than once.
        agent_ids = set(payload.new_agent_ids)

        for agent_id in agent_ids:

            user: UserResponseDTO = await self._organization_client.get_user_by_id(
                user_id=agent_id
            )

            message = (
                f"Ticket {payload.ticket_id} has been escalated to you. "
                f"Please review and acknowledge the ticket."
            )

            # Save notification.
            notification = NotificationAggregate.create(
                id=self._id_generator.generate_random_id(),
                user_id=agent_id,
                title="Ticket Forwarded to You",
                message=message,
                notification_type=NotificationType.TICKET_ESCALATED,
                reference_id=payload.ticket_id,
            )

            await self._notification_repository.save(notification)

            # Send email.
            await self._email_sender.send(
                to=user.email,
                subject="Ticket Escalated to you",
                body=f"""
                    Ticket Management System - Ticket Escalated

                    A ticket has been forwarded to you.

                    Ticket Details
                    --------------
                    Ticket ID: {payload.ticket_id}

                    Assignment Details
                    ------------------
                    Previous Team ID: {payload.previous_team_id or "N/A"}
                    Previous Agent ID: {payload.previous_agent_id or "N/A"}

                    New Responsible Agent: {user.username}

                    Action Required
                    ---------------
                    Please review and acknowledge this ticket.
                """,
            )
