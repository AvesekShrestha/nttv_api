from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from analytics.infrastructure.persistence.sqlalchemy.database import get_session
from analytics.config.container import container

from analytics.application.assignment_analytics.dto.assignment_dto import (
    TicketDurationDTO,
)


router = APIRouter()


@router.get(
    "/tickets/{ticket_id}/duration",
    response_model=TicketDurationDTO,
)
async def get_ticket_duration(
    ticket_id: str,
    session: AsyncSession = Depends(get_session),
):
    container.session.override(session)
    service = container.assignment_analytics_service()

    result = await service.get_ticket_duration(
        ticket_id=ticket_id,
    )

    return result


@router.get(
    "/tickets/{ticket_id}/agents/{agent_id}/duration",
    response_model=TicketDurationDTO,
)
async def get_agent_ticket_duration(
    ticket_id: str,
    agent_id: str,
    session: AsyncSession = Depends(get_session),
):
    container.session.override(session)
    service = container.assignment_analytics_service()

    result = await service.get_ticket_duration(
        ticket_id=ticket_id,
        agent_id=agent_id,
    )

    return result
