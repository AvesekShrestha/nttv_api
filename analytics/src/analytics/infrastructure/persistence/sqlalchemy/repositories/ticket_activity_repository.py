from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from analytics.application.interfaces.ticket_activity_repository_interface import ITicketActivityRepository
from analytics.application.ticket_activity.dto.ticket_activity_dto import TicketActivityDTO
from analytics.domain.ticket_activity.entity.ticket_activity_entity import TicketActivityEntity
from analytics.infrastructure.persistence.sqlalchemy.models.ticket_activity_model import TicketActivityModel
from analytics.infrastructure.persistence.sqlalchemy.mappers.ticket_activity_mapper import TicketActivityMapper


class TicketActivityRepository(ITicketActivityRepository):

    def __init__(self, session : AsyncSession) -> None:
        self.session = session

    async def get_by_id(self, activity_id: str) -> TicketActivityEntity | None:
        statement = select(TicketActivityModel).where(TicketActivityModel.id == activity_id)
        result = await self.session.execute(statement)

        activity = result.scalar_one_or_none()

        if activity is None: return None
        return TicketActivityMapper.to_entity(activity)

    async def get_by_ticket_and_agent(
        self,
        ticket_id: str,
        agent_id: str,
    ) -> list[TicketActivityDTO]:

        statement = (
            select(TicketActivityModel)
            .where(
                TicketActivityModel.ticket_id == ticket_id,
                TicketActivityModel.agent_id == agent_id,
            )
            .order_by(TicketActivityModel.occurred_at.asc())
        )

        result = await self.session.execute(statement)
        activities = result.scalars().all()

        return [
            TicketActivityDTO.model_validate(activity)
            for activity in activities
        ]

    async def save(self, entity: TicketActivityEntity) -> None:

        activity = TicketActivityMapper.to_model(entity)

        await self.session.merge(activity)
        await self.session.flush()

