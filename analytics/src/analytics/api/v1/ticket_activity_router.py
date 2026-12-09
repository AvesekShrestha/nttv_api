from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from analytics.application.ticket_activity.dto.ticket_activity_dto import TicketActivityDTO
from analytics.infrastructure.persistence.sqlalchemy.database import get_session
from analytics.config.container import container

router = APIRouter()


@router.get("/tickets/{ticket_id}/agent/{agent_id}/activities", response_model=list[TicketActivityDTO])
async def get_activities_by_ticket(
    ticket_id: str,
    agent_id: str,
    session: AsyncSession = Depends(get_session),
):
    container.session.override(session)
    service = container.ticket_activity_service()
    return await service.get_by_ticket_and_agent(ticket_id=ticket_id, agent_id=agent_id)
