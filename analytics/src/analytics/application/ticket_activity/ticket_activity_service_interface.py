from abc import ABC, abstractmethod

from analytics.application.ticket_activity.dto.ticket_activity_dto import TicketActivityDTO

class ITicketActivityService(ABC):

    @abstractmethod
    async def get_by_ticket_and_agent(self, ticket_id : str, agent_id : str) -> list[TicketActivityDTO] :
        pass
