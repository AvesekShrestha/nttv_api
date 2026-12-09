from abc import ABC, abstractmethod

from analytics.application.ticket_activity.dto.ticket_activity_dto import (
    TicketActivityDTO,
)
from analytics.application.ticket_activity.dto.ticket_activity_query_dto import (
    AgentActivitySummaryQueryDTO,
)
from analytics.domain.ticket_activity.entity.ticket_activity_entity import TicketActivityEntity


class ITicketActivityRepository(ABC):

    @abstractmethod
    async def get_by_id(self, activity_id : str) -> TicketActivityEntity | None: 
        pass

    @abstractmethod
    async def save(self, entity : TicketActivityEntity) -> None : 
        pass

    @abstractmethod
    async def get_by_ticket_and_agent(
        self,
        ticket_id: str,
        agent_id: str,
    ) -> list[TicketActivityDTO]:
        pass
