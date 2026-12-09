from analytics.application.performance_metric.dto.performance_metric_dto import (
    PerformanceMetricQueryDTO,
    PerformanceMetricDTO
)
from analytics.application.performance_metric.exceptions.performance_not_found_exception import PerformanceNotFound
from analytics.application.performance_metric.performance_metric_service_interface import (
    IPerformanceMetricService,
)
from analytics.application.interfaces.performance_metric_repository_interface import (
    IPerformanceMetricRepository,
)
from analytics.domain.performance_mertic.entity.performance_matric_entity import (
    PerformanceMetricEntity,
)


class PerformanceMetricService(IPerformanceMetricService):

    def __init__(
        self,
        performance_metric_repository: IPerformanceMetricRepository,
    ):
        self._performance_metric_repository = performance_metric_repository

    async def get_performance(
        self,
        query: PerformanceMetricQueryDTO,
    ) -> PerformanceMetricDTO:

        result = await self._performance_metric_repository.get_performance(query)

        if result is None:
            return PerformanceMetricDTO(
                id="0",
                dimension_type=query.dimension_type,
                dimension_id=query.dimension_id,
                tickets_received=0,
                tickets_acknowledged=0,
                tickets_resolved=0,
                tickets_forwarded=0,
                tickets_escalated=0,
                acknowledgment_sla_eligible=0,
                acknowledgment_sla_breached=0,
                resolution_sla_eligible=0,
                resolution_sla_breached=0,
            )

        return result
