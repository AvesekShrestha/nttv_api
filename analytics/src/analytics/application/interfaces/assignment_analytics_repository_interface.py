from abc import ABC, abstractmethod
from typing import Optional

from analytics.application.assignment_analytics.dto.assignment_dto import TicketDurationDTO
from analytics.domain.assignment_analytics.entity.assignment_analytics_entity import AssignmentAnalyticsEntity

class IAssignmentAnalyticsRepository(ABC):

    @abstractmethod
    async def save(
        self,
        entity: AssignmentAnalyticsEntity,
    ) -> None:
        pass

    @abstractmethod
    async def get_by_assignmnet_id(
        self,
        assignment_id: str,
    ) -> Optional[AssignmentAnalyticsEntity]:
        pass

    @abstractmethod
    async def get_ticket_duration(
        self,
        ticket_id : str,
        agent_id : str | None = None
    ) -> TicketDurationDTO | None:
        pass
