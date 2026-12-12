from pydantic import ValidationError

from notification.application.shared.event_handler_interface import IEventHandler
from notification.application.shared.id_generator_interface import IIdGenerator
from notification.domain.events.kafka_event import KafkaEvent
from notification.domain.events.ticket.sla_brached_event import SLABreachedEvent
from notification.application.exceptions.kafka_event_exception import MissingRequiredAttributeException
from notification.application.shared.email_sender_interface import EmailSenderInterface

from notification.application.interfaces.notification_repository_interface import INotificationRepository
from notification.domain.notification.notification_aggregate import NotificationAggregate
from notification.domain.notification.notification_type import NotificationType
from notification.application.shared.organization_client_interface import IOrganizationClient
from notification.application.shared.ticket_client_interface import ITicketClient

from src.notification.application.shared.assignment_response_dto import AssignmentResponseDTO
from src.notification.application.shared.user_response_dto import UserResponseDTO


class SLABreachedHandler(IEventHandler):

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
        return "ticket.breached"

    async def handle(self, event: KafkaEvent[dict]) -> None:

        try:
            payload = SLABreachedEvent.model_validate(event.data)

        except ValidationError as e:
            raise MissingRequiredAttributeException(
                f"Required attribute is missing or null in ticket.sla_breached event: {e}"
            ) from e

        assignment: AssignmentResponseDTO = (
            await self._ticket_client.get_assignment_by_id(
                assignment_id=payload.assignment_id
            )
        )

        if payload.sla_type == "ACKNOWLEDGMENT":
            await self._notify_acknowledgment_breach(
                assignment=assignment,
            )

        elif payload.sla_type == "RESOLUTION":
            await self._notify_resolution_breach(
                payload=payload,
                assignment=assignment,
            )

    async def _notify_acknowledgment_breach(
        self,
        assignment: AssignmentResponseDTO,
    ) -> None:

        # Collect all eligible agents who can claim the ticket.
        agent_ids = {
            agent.agent_id
            for team in assignment.team_recipients
            for agent in team.agents
            if agent.can_claim
        }

        for agent_id in agent_ids:
            await self._send_notification(
                agent_id=agent_id,
                ticket_id=assignment.ticket_id,
                sla_type="ACKNOWLEDGMENT",
                message=(
                    f"Ticket {assignment.ticket_id} has breached its "
                    "acknowledgment SLA. You can now claim this ticket."
                ),
            )

    async def _notify_resolution_breach(
        self,
        payload: SLABreachedEvent,
        assignment: AssignmentResponseDTO,
    ) -> None:

        agent_id = assignment.responsible_agent_id

        if agent_id is None:
            return

        await self._send_notification(
            agent_id=agent_id,
            ticket_id=payload.ticket_id,
            sla_type="RESOLUTION",
            message=(
                f"Ticket {payload.ticket_id} has breached its "
                "resolution SLA. Please resolve this ticket."
            ),
        )

    async def _send_notification(
        self,
        agent_id: str,
        ticket_id: str,
        sla_type: str,
        message: str,
    ) -> None:

        notification = NotificationAggregate.create(
            id=self._id_generator.generate_random_id(),
            user_id=agent_id,
            title=f"{sla_type} SLA Breached",
            message=message,
            notification_type=NotificationType.SLA_BREACHED,
            reference_id=ticket_id,
        )

        await self._notification_repository.save(notification)

        user: UserResponseDTO = await self._organization_client.get_user_by_id(
            user_id=agent_id
        )

        subject = f"{sla_type} SLA Breached"

        body = f"""
            Ticket Management System - SLA Alert

            Ticket Details
            --------------
            Ticket ID: {ticket_id}
            SLA Type: {sla_type}

            Notification
            ------------
            {message}
        """

        await self._email_sender.send(
            to=user.email,
            subject=subject,
            body=body,
        )
