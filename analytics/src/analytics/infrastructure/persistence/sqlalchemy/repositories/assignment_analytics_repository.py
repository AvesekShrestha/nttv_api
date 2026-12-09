from typing import Optional

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from analytics.application.assignment_analytics.dto.assignment_dto import TicketDurationDTO
from analytics.application.interfaces.assignment_analytics_repository_interface import IAssignmentAnalyticsRepository
from analytics.domain.assignment_analytics.entity.assignment_analytics_entity import AssignmentAnalyticsEntity
from analytics.infrastructure.persistence.sqlalchemy.models.assignment_analytics_model import AssignmentAnalyticsModel


class AssignmentAnalyticsRepository(IAssignmentAnalyticsRepository):
    def __init__(self, session: AsyncSession):
        self.session = session

    async def save(self, entity: AssignmentAnalyticsEntity) -> None:
        assignment = self._to_model(entity)
        await self.session.merge(assignment)
        await self.session.flush()

    async def get_by_assignmnet_id(
        self,
        assignment_id: str,
    ) -> Optional[AssignmentAnalyticsEntity]:

        statement = select(AssignmentAnalyticsModel).where(
            AssignmentAnalyticsModel.assignment_id == assignment_id
        )

        result = await self.session.execute(statement)
        assignment = result.scalar_one_or_none()

        if assignment is None:
            return None

        return self._to_domain(assignment)

    async def get_ticket_duration(
        self,
        ticket_id: str,
        agent_id: str | None = None,
    ) -> TicketDurationDTO | None:

        acknowledgment_duration = func.extract(
            "epoch",
            AssignmentAnalyticsModel.acknowledged_at
            - AssignmentAnalyticsModel.assigned_at,
        )

        handling_duration = func.extract(
            "epoch",
            AssignmentAnalyticsModel.exited_at
            - AssignmentAnalyticsModel.acknowledged_at,
        )

        statement = select(
            func.coalesce(
                func.sum(acknowledgment_duration),
                0,
            ).label("total_acknowledgment_time"),

            func.coalesce(
                func.sum(handling_duration),
                0,
            ).label("total_hold_time"),
        ).where(
            AssignmentAnalyticsModel.ticket_id == ticket_id,
            AssignmentAnalyticsModel.acknowledged_at.is_not(None),
        )

        if agent_id is not None:
            statement = statement.where(
                AssignmentAnalyticsModel.agent_id == agent_id
            )

        result = await self.session.execute(statement)
        row = result.one()

        return TicketDurationDTO(
            ticket_id=ticket_id,
            total_acknowledgment_time_seconds=float(
                row.total_acknowledgment_time
            ),
            total_hold_time_seconds=float(
                row.total_hold_time
            ),
        )

    def _to_domain(
        self,
        model: AssignmentAnalyticsModel,
    ) -> AssignmentAnalyticsEntity:
        return AssignmentAnalyticsEntity(
            assignment_id=model.assignment_id,
            ticket_id=model.ticket_id,
            agent_id=model.agent_id,
            team_id=model.team_id,
            assignment_type=model.assignment_type,
            previous_assignment_id=model.previous_assignment_id,
            previous_agent_id=model.previous_agent_id,
            assigned_at=model.assigned_at,
            acknowledged_at=model.acknowledged_at,
            exited_at=model.exited_at,
            exit_type=model.exit_type,
            acknowledgment_time_seconds=model.acknowledgment_time_seconds,
            handling_time_seconds=model.handling_time_seconds,
            acknowledgment_sla_deadline=model.acknowledgment_sla_deadline,
            resolution_sla_deadline=model.resolution_sla_deadline,
            acknowledgment_sla_breached_at=model.acknowledgment_sla_breached_at,
            resolution_sla_breached_at=model.resolution_sla_breached_at,
        )

    def _to_model(
        self,
        entity: AssignmentAnalyticsEntity,
    ) -> AssignmentAnalyticsModel:
        return AssignmentAnalyticsModel(
            id=entity.id,
            ticket_id=entity.ticket_id,
            assignment_id=entity.assignment_id,
            agent_id=entity.agent_id,
            team_id=entity.team_id,
            assignment_type=entity.assignment_type if entity.assignment_type else None,
            previous_assignment_id=entity.previous_assignment_id,
            previous_agent_id=entity.previous_agent_id,
            assigned_at=entity.assigned_at,
            acknowledged_at=entity.acknowledged_at,
            exited_at=entity.exited_at,
            exit_type=entity.exit_type,

            # Persist calculated durations
            acknowledgment_time_seconds=entity.acknowledgment_time_seconds,
            handling_time_seconds=entity.handling_time_seconds,

            acknowledgment_sla_deadline=entity.acknowledgment_sla_deadline,
            resolution_sla_deadline=entity.resolution_sla_deadline,
            acknowledgment_sla_breached_at=entity.acknowledgment_sla_breached_at,
            resolution_sla_breached_at=entity.resolution_sla_breached_at,
        )

