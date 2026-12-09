from abc import abstractmethod, ABC

from analytics.application.ticket_analytics.dto.ticket_analytics_dto import TicketAnalyticsDTO, TicketDistributionResponseDTO, TicketSummaryResponseDTO
from analytics.application.ticket_analytics.dto.ticket_analytics_query_dto import TicketAnalyticsQueryDTO
from analytics.application.ticket_analytics.dto.ticket_distribution_query_dto import TicketDistributionQueryDTO
from analytics.domain.ticket_analytics.entity.ticket_analytics_entity import TicketAnalyticsEntity

class ITicketAnalyticsRepository(ABC):

    @abstractmethod
    async def get_by_ticket_id(self, ticket_id : str) -> TicketAnalyticsEntity | None: pass

    @abstractmethod
    async def get_ticket_summary(self, query : TicketAnalyticsQueryDTO) ->  TicketSummaryResponseDTO:
        pass

    @abstractmethod
    async def get_by_resolved_by(self, query : TicketAnalyticsQueryDTO) -> list[TicketAnalyticsDTO] : 
        pass

    @abstractmethod
    async def get_ticket_distribution(self, query : TicketDistributionQueryDTO) -> TicketDistributionResponseDTO: 
        pass

    @abstractmethod
    async def save(self, entity : TicketAnalyticsEntity) -> None: pass
