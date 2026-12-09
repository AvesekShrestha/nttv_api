from sqlalchemy import select, func, cast, Date
from sqlalchemy.ext.asyncio import AsyncSession

from analytics.application.interfaces.agent_score_repository_interface import (
    IAgentScoreRepository,
)
from analytics.application.agent_score.dto.agent_score_dto import (
    LeaderboardQueryDTO,
    LeaderboardDTO,
    AgentScoreHistoryDTO,
    AgentScoreHistoryQueryDTO,
    ActivityScoreBreakdownDTO,
)
from analytics.domain.agent_score.entity.agent_score_entity import AgentScoreEntity
from analytics.infrastructure.persistence.sqlalchemy.models.agent_score_model import (
    AgentScoreModel,
)
from analytics.infrastructure.persistence.sqlalchemy.mappers.agent_score_mapper import (
    AgentScoreMapper,
)


class AgentScoreRepository(IAgentScoreRepository):

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_leaderboard(
        self,
        query: LeaderboardQueryDTO,
    ) -> list[LeaderboardDTO]:

        total_points = func.sum(AgentScoreModel.points)

        statement = select(
            AgentScoreModel.agent_id,
            total_points.label("total_points"),
            func.dense_rank().over(
                order_by=total_points.desc()
            ).label("rank"),
        ).where(
            AgentScoreModel.agent_id.is_not(None)
        )

        if query.start_date is not None:
            statement = statement.where(
                cast(AgentScoreModel.occurred_at, Date)
                >= query.start_date
            )

        if query.end_date is not None:
            statement = statement.where(
                cast(AgentScoreModel.occurred_at, Date)
                <= query.end_date
            )

        statement = statement.group_by(
            AgentScoreModel.agent_id
        ).order_by(
            total_points.desc()
        )

        result = await self._session.execute(statement)
        rows = result.all()

        return [
            LeaderboardDTO(
                rank=row.rank,
                agent_id=row.agent_id,
                total_points=row.total_points,
            )
            for row in rows
        ]

    async def get_agent_score_history(
        self,
        agent_id: str,
        query: AgentScoreHistoryQueryDTO,
    ) -> AgentScoreHistoryDTO:

        statement = select(
            AgentScoreModel.activity_type,
            AgentScoreModel.occurred_at,
            func.coalesce(
                func.sum(AgentScoreModel.points),
                0,
            ).label("total_points"),
        ).where(
            AgentScoreModel.agent_id == agent_id
        )

        if query.start_date is not None:
            statement = statement.where(
                cast(AgentScoreModel.occurred_at, Date)
                >= query.start_date
            )

        if query.end_date is not None:
            statement = statement.where(
                cast(AgentScoreModel.occurred_at, Date)
                <= query.end_date
            )

        statement = statement.group_by(
            AgentScoreModel.activity_type,
            AgentScoreModel.occurred_at,
        ).order_by(
            AgentScoreModel.occurred_at.desc()
        )

        result = await self._session.execute(statement)
        rows = result.all()

        activity_breakdown = [
            ActivityScoreBreakdownDTO(
                activity_type=row.activity_type,
                total_points=row.total_points,
                occurred_at=row.occurred_at,
            )
            for row in rows
        ]

        total_points = sum(
            item.total_points for item in activity_breakdown
        )

        return AgentScoreHistoryDTO(
            agent_id=agent_id,
            total_points=total_points,
            activity_breakdown=activity_breakdown,
        )

    async def save(self, entity: AgentScoreEntity) -> None:

        score = AgentScoreMapper.to_model(entity=entity)

        await self._session.merge(score)
        await self._session.flush()

    async def get_all_agents_score_history(
        self,
        query: AgentScoreHistoryQueryDTO,
    ) -> list[AgentScoreHistoryDTO]:

        statement = select(
            AgentScoreModel.agent_id,
            AgentScoreModel.activity_type,
            AgentScoreModel.occurred_at,
            func.sum(AgentScoreModel.points).label("total_points"),
        ).where(
            AgentScoreModel.agent_id.is_not(None)
        )

        if query.start_date is not None:
            statement = statement.where(
                cast(AgentScoreModel.occurred_at, Date)
                >= query.start_date
            )

        if query.end_date is not None:
            statement = statement.where(
                cast(AgentScoreModel.occurred_at, Date)
                <= query.end_date
            )

        statement = statement.group_by(
            AgentScoreModel.agent_id,
            AgentScoreModel.activity_type,
            AgentScoreModel.occurred_at,
        ).order_by(
            AgentScoreModel.agent_id,
            AgentScoreModel.occurred_at.desc(),
        )

        result = await self._session.execute(statement)
        rows = result.all()

        histories: dict[str, list[ActivityScoreBreakdownDTO]] = {}

        for row in rows:
            histories.setdefault(row.agent_id, []).append(
                ActivityScoreBreakdownDTO(
                    activity_type=row.activity_type,
                    total_points=row.total_points,
                    occurred_at=row.occurred_at,
                )
            )

        return [
            AgentScoreHistoryDTO(
                agent_id=agent_id,
                total_points=sum(
                    activity.total_points
                    for activity in activities
                ),
                activity_breakdown=activities,
            )
            for agent_id, activities in histories.items()
        ]
