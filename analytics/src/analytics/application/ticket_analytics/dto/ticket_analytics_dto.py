from datetime import date,datetime

from pydantic import BaseModel, ConfigDict

from analytics.application.ticket_analytics.dto.ticket_distribution_query_dto import TicketDistributionGroupBy

class TicketDistributionDTO(BaseModel):
    model_config = {"frozen": True}
    name : str
    total : int

class TicketDistributionResponseDTO(BaseModel):
    model_config = {"frozen": True}
    group_by: str
    items: list[TicketDistributionDTO]

class TicketAnalyticsDTO(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    ticket_id: str
    category_id: str
    created_by: str
    priority: str
    current_status: str
    created_at: datetime
    resolved_at: datetime | None = None
    resolved_by: str | None = None

class TicketSummaryResponseDTO(BaseModel) : 
    total_tickets: int
    resolved_tickets: int
    unresolved_tickets: int

