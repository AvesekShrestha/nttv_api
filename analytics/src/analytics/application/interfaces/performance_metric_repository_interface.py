from abc import ABC, abstractmethod
from analytics.application.performance_metric.dto.performance_metric_dto import (
    PerformanceMetricDTO, PerformanceMetricQueryDTO
) 
from analytics.domain.performance_mertic.entity.performance_matric_entity import (
    PerformanceMetricEntity,
)


class IPerformanceMetricRepository(ABC):

    @abstractmethod
    async def save(
        self,
        metric: PerformanceMetricEntity,
    ) -> None:
        pass

    @abstractmethod
    async def get_by_dimension(
        self,
        dimension_type: str,
        dimension_id: str,
    ) -> PerformanceMetricEntity | None:
        pass


    @abstractmethod
    async def get_performance(
        self,
        query: PerformanceMetricQueryDTO,
    ) -> PerformanceMetricDTO | None:
        pass
