from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.dialects.postgresql import insert

from analytics.application.interfaces.performance_metric_repository_interface import (
    IPerformanceMetricRepository,
)
from analytics.application.performance_metric.dto.performance_metric_dto import PerformanceMetricDTO, PerformanceMetricQueryDTO
from analytics.domain.performance_mertic.entity.performance_matric_entity import (
    PerformanceMetricEntity,
)
from analytics.infrastructure.persistence.sqlalchemy.models.performance_metric_model import (
    PerformanceMetricModel,
)
from analytics.infrastructure.persistence.sqlalchemy.mappers.performance_metric_mapper import (
    PerformanceMetricMapper,
)
from analytics.application.shared.id_generator_interface import IIdGenerator


class PerformanceMetricRepository(IPerformanceMetricRepository):

    def __init__(
        self,
        session: AsyncSession,
    ) -> None:
        self._session = session

    async def save(
        self,
        metric: PerformanceMetricEntity,
    ) -> None:

        model = PerformanceMetricMapper.to_model(metric)
        await self._session.merge(model)
        await self._session.flush()

    async def get_by_dimension(
        self,
        dimension_type: str,
        dimension_id: str,
    ) -> PerformanceMetricEntity | None:

        stmt = select(PerformanceMetricModel).where(
            PerformanceMetricModel.dimension_type == dimension_type,
            PerformanceMetricModel.dimension_id == dimension_id,
        )

        result = await self._session.execute(stmt)

        model = result.scalar_one_or_none()

        if model is None:
            return None

        return PerformanceMetricMapper.to_entity(model)


    async def get_performance(
        self,
        query: PerformanceMetricQueryDTO,
    ) -> PerformanceMetricDTO | None:

        statement = select(PerformanceMetricModel).where(
            PerformanceMetricModel.dimension_type == query.dimension_type,
            PerformanceMetricModel.dimension_id == query.dimension_id,
        )

        result = await self._session.execute(statement)
        model = result.scalar_one_or_none()

        if model is None:
            return None

        return self._to_metric_response(model)

    def _to_metric_response(
        self,
        model: PerformanceMetricModel,
    ) -> PerformanceMetricDTO:
        return PerformanceMetricDTO(
            id=model.id,
            dimension_type=model.dimension_type,
            dimension_id=model.dimension_id,
            tickets_received=model.tickets_received,
            tickets_acknowledged=model.tickets_acknowledged,
            tickets_resolved=model.tickets_resolved,
            tickets_forwarded=model.tickets_forwarded,
            tickets_escalated=model.tickets_escalated,
            acknowledgment_sla_eligible=model.acknowledgment_sla_eligible,
            acknowledgment_sla_breached=model.acknowledgment_sla_breached,
            resolution_sla_eligible=model.resolution_sla_eligible,
            resolution_sla_breached=model.resolution_sla_breached,
        )
