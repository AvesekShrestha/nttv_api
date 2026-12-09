from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from analytics.config.container import container
from analytics.infrastructure.persistence.sqlalchemy.database import (
    get_session,
)
from analytics.application.agent_score.dto.agent_score_dto import (
    LeaderboardQueryDTO, LeaderboardDTO, AgentScoreHistoryDTO, AgentScoreHistoryQueryDTO, ActivityScoreBreakdownDTO
)

router = APIRouter()


@router.get(
    "/leaderboard",
    response_model=list[LeaderboardDTO],
)
async def get_leaderboard(
    query: LeaderboardQueryDTO = Query(),
    session: AsyncSession = Depends(get_session),
):
    container.session.override(session)

    service = container.agent_score_service()

    return await service.get_leaderboard(query=query)


@router.get(
    "/agents/{agent_id}/history",
    response_model=AgentScoreHistoryDTO,
)
async def get_agent_score_history(
    agent_id: str,
    query: AgentScoreHistoryQueryDTO = Query(),
    session: AsyncSession = Depends(get_session),
):
    container.session.override(session)

    service = container.agent_score_service()

    return await service.get_agent_score_history(
        agent_id=agent_id,
        query=query,
    )

@router.get(
    "/agent-scores",
    response_model=list[AgentScoreHistoryDTO]
)
async def get_all_agents_score_history(
        query: AgentScoreHistoryQueryDTO = Query(),
        session : AsyncSession = Depends(get_session)
):
    container.session.override(session)
    service = container.agent_score_service()

    return await service.get_all_agents_score_history(
        query=query
    )
