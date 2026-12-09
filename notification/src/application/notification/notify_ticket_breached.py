from datetime import datetime
from typing import Literal

from src.application.dto.inbox_notification_dto import (
    InboxRecipient,
    RecordTicketEventRequest,
)
from src.application.interfaces.inbox_repository_interface import (
    InboxRepositoryInterface,
)
from src.application.shared.ticket_client_interface import (
    TicketClientInterface,
)


class NotifyTicketBreached:
    def __init__(
        self,
        ticket_client: TicketClientInterface,
        inbox_repository: InboxRepositoryInterface,
    ):
        self.ticket_client = ticket_client
        self.inbox_repository = inbox_repository

    async def execute(
        self,
        *,
        event_id: str,
        occurred_at: datetime,
        ticket_id: str,
        assignment_id: str,
        sla_type: Literal["ACKNOWLEDGMENT", "RESOLUTION"],
        agent_id: str | None,
        team_id: str | None,
        deadline_at: datetime,
        source_topic: str = "ticket.events",
    ) -> bool:
        ticket = await self.ticket_client.get_ticket(
            ticket_id
        )

        assignment = await self.ticket_client.get_assignment(
            assignment_id
        )

        if assignment.ticket_id != ticket.id:
            raise ValueError(
                "Assignment does not belong to this ticket"
            )

        eligibility: dict[str, bool] = {}

        for team in assignment.team_recipients:
            for agent in team.agents:
                eligibility[agent.agent_id] = (
                    eligibility.get(agent.agent_id, False)
                    or agent.can_claim
                )

        # Prefer the agent recorded when the breach occurred.
        owner_id = (
            agent_id
            or assignment.responsible_agent_id
            or assignment.primary_agent_id
        )

        if owner_id is not None:
            eligibility.setdefault(owner_id, False)

        if not eligibility:
            raise ValueError(
                "Assignment has no notification recipients"
            )

        if sla_type == "ACKNOWLEDGMENT":
            title = "Acknowledgment SLA breached"
            explanation = (
                "The acknowledgment deadline for this "
                "assignment was missed."
            )
            action = (
                "Please review and acknowledge the ticket "
                "if it still requires acknowledgment."
            )
        else:
            title = "Resolution SLA breached"
            explanation = (
                "The resolution deadline for this "
                "assignment was missed."
            )
            action = (
                "Please review the ticket and update "
                "its resolution progress."
            )

        recipients = []

        for recipient_id, can_claim in sorted(
            eligibility.items()
        ):
            requires_action = (
                recipient_id == owner_id
                if owner_id is not None
                else can_claim
            )

            message_parts = [explanation]

            if requires_action:
                message_parts.append(action)

            message_parts.extend(
                [
                    "",
                    f"Ticket: {ticket.title}",
                    f"Ticket ID: {ticket.id}",
                    f"Assignment ID: {assignment.id}",
                    f"SLA type: {sla_type}",
                    f"Deadline: {deadline_at.isoformat()}",
                    f"Detected at: {occurred_at.isoformat()}",
                ]
            )

            if team_id:
                message_parts.append(
                    f"Team ID: {team_id}"
                )

            recipients.append(
                InboxRecipient(
                    user_id=recipient_id,
                    title=title,
                    message="\n".join(message_parts),
                    requires_action=requires_action,
                    send_email=requires_action,
                )
            )

        return await self.inbox_repository.record_event(
            RecordTicketEventRequest(
                source_topic=source_topic,
                event_id=event_id,
                event_type="ticket.breached",
                occurred_at=occurred_at,
                ticket_id=ticket.id,
                assignment_id=assignment.id,
                recipients=tuple(recipients),
            )
        )
