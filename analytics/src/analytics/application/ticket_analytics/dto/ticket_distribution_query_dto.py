from enum import Enum

from pydantic import ConfigDict

from analytics.application.ticket_analytics.dto.ticket_analytics_query_dto import (
    TicketAnalyticsQueryDTO,
)


class TicketDistributionGroupBy(str, Enum):
    STATUS = "status"
    PRIORITY = "priority"
    CATEGORY = "category"


class TicketDistributionQueryDTO(TicketAnalyticsQueryDTO):

    model_config = ConfigDict(frozen=True)
    group_by: TicketDistributionGroupBy
