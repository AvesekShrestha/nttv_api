from abc import ABC, abstractmethod

from analytics.application.performance_metric.dto.performance_metric_dto import (
    PerformanceMetricQueryDTO,
    PerformanceMetricDTO
)


class IPerformanceMetricService(ABC):

    @abstractmethod
    async def get_performance(
            self,
            query : PerformanceMetricQueryDTO
    ) -> PerformanceMetricDTO :
        pass


