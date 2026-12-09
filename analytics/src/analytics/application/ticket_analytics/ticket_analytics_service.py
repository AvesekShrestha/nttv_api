from analytics.application.ticket_analytics.ticket_analytics_service_interface import (
    ITicketAnalyticsService,
)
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
from analytics.application.interfaces.ticket_analytics_repository_interface import (
    ITicketAnalyticsRepository,
)

class TicketAnalyticsService(ITicketAnalyticsService):

    def __init__(
        self,
        ticket_analytics_repository: ITicketAnalyticsRepository,
    ):
        self._ticket_analytics_repository = ticket_analytics_repository

    async def get_ticket_summary(
        self,
        query: TicketAnalyticsQueryDTO,
    ) -> TicketSummaryResponseDTO:

        return await self._ticket_analytics_repository.get_ticket_summary(
            query
        )

    async def get_ticket_distribution(
        self,
        query: TicketDistributionQueryDTO,
    ) -> TicketDistributionResponseDTO:

        return await self._ticket_analytics_repository.get_ticket_distribution(
            query
        )

    async def get_by_resolved_by(
        self,
        query: TicketAnalyticsQueryDTO,
    ) -> list[TicketAnalyticsDTO]:

        return await self._ticket_analytics_repository.get_by_resolved_by(
            query
        )
