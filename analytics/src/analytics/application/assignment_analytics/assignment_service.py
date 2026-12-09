from analytics.application.assignment_analytics.dto.assignment_dto import (
    TicketDurationDTO,
)
from analytics.application.interfaces.assignment_analytics_repository_interface import (
    IAssignmentAnalyticsRepository,
)
from analytics.application.assignment_analytics.assignment_service_interface import (
    IAssignmentAnalyticsService,
)


class AssignmentAnalyticsService(IAssignmentAnalyticsService):

    def __init__(
        self,
        assignment_analytics_repository: IAssignmentAnalyticsRepository,
    ):
        self._assignment_analytics_repository = assignment_analytics_repository

    async def get_ticket_duration(
        self,
        ticket_id: str,
        agent_id: str | None = None,
    ) -> TicketDurationDTO | None:

        return await self._assignment_analytics_repository.get_ticket_duration(
            ticket_id=ticket_id,
            agent_id=agent_id,
        )
