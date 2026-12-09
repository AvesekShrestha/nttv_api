from abc import ABC, abstractmethod

from analytics.application.ticket_analytics.dto.ticket_analytics_query_dto import (
    TicketAnalyticsQueryDTO,
)
from analytics.application.ticket_analytics.dto.ticket_distribution_query_dto import (
    TicketDistributionQueryDTO,
)
from analytics.application.ticket_analytics.dto.ticket_analytics_dto import (
    TicketAnalyticsDTO,
    TicketSummaryResponseDTO,
    TicketDistributionResponseDTO,
)

class ITicketAnalyticsService(ABC):

    @abstractmethod
    async def get_ticket_summary(
        self,
        query: TicketAnalyticsQueryDTO,
    ) -> TicketSummaryResponseDTO:
        pass

    @abstractmethod
    async def get_ticket_distribution(
        self,
        query: TicketDistributionQueryDTO,
    ) -> TicketDistributionResponseDTO:
        pass

    @abstractmethod
    async def get_by_resolved_by(self, query : TicketAnalyticsQueryDTO) -> list[TicketAnalyticsDTO] : 
        pass
