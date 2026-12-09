from fastapi import APIRouter, Depends, Query
from dependency_injector.wiring import inject, Provide

from analytics.config.container import container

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
from sqlalchemy.ext.asyncio import AsyncSession
from analytics.infrastructure.persistence.sqlalchemy.database import get_session


router = APIRouter()

@router.get("/tickets/", response_model=list[TicketAnalyticsDTO])
async def get_by_resolved_by(
    query: TicketAnalyticsQueryDTO = Query(),
    session : AsyncSession = Depends(get_session),
):
    container.session.override(session)
    service = container.ticket_analytics_service()
    return await service.get_by_resolved_by(query)

@router.get("/tickets/summary", response_model=TicketSummaryResponseDTO)
async def get_ticket_summary(
    query: TicketAnalyticsQueryDTO = Query(),
    session : AsyncSession = Depends(get_session),
):

    container.session.override(session)
    service = container.ticket_analytics_service()
    return await service.get_ticket_summary(query)

@router.get("/tickets/distribution", response_model=TicketDistributionResponseDTO)
async def get_ticket_distribution(
    query: TicketDistributionQueryDTO = Query(),
    session : AsyncSession = Depends(get_session),
):
    container.session.override(session)
    service = container.ticket_analytics_service()
    return await service.get_ticket_distribution(query)


