from abc import ABC, abstractmethod

from analytics.application.assignment_analytics.dto.assignment_dto import (
    TicketDurationDTO,
)


class IAssignmentAnalyticsService(ABC):

    @abstractmethod
    async def get_ticket_duration(
        self,
        ticket_id: str,
        agent_id: str | None = None,
    ) -> TicketDurationDTO | None:
        pass
