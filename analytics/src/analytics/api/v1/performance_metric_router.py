from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from analytics.infrastructure.persistence.sqlalchemy.database import get_session
from analytics.config.container import container

from analytics.application.performance_metric.dto.performance_metric_dto import (
    PerformanceMetricDTO,
    PerformanceMetricQueryDTO,
)

router = APIRouter(prefix="/performance", tags=["Performance Metrics"])

@router.get(
    "/",
    response_model=PerformanceMetricDTO,
)
async def get_performance(
    query: PerformanceMetricQueryDTO = Query(),
    session : AsyncSession = Depends(get_session)
):
    container.session.override(session)
    service = container.performance_metric_service()
    result = await service.get_performance(query)

    return result
