from datetime import datetime

from analytics.application.ticket_activity.dto.ticket_activity_dto import (
    TicketActivityDTO
)
from analytics.application.ticket_activity.ticket_activity_service_interface import (
    ITicketActivityService,
)
from analytics.application.interfaces.ticket_activity_repository_interface import (
    ITicketActivityRepository,
)


class TicketActivityService(ITicketActivityService):

    def __init__(
        self,
        ticket_activity_repository: ITicketActivityRepository,
    ):
        self._ticket_activity_repository = ticket_activity_repository

    async def get_by_ticket_and_agent(self, ticket_id: str, agent_id: str) -> list[TicketActivityDTO]:
        return await self._ticket_activity_repository.get_by_ticket_and_agent(ticket_id=ticket_id, agent_id=agent_id)

