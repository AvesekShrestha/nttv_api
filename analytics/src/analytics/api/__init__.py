from fastapi import APIRouter

from analytics.api.v1.analytics_router import (
    router as ticket_analytics_router,
)
from analytics.api.v1.performance_metric_router import (
    router as performance_metric_router,
)
from analytics.api.v1.ticket_activity_router import (
    router as ticket_activity_router,
)
from analytics.api.v1.agent_score_router import (
    router as agent_score_router,
)
from analytics.api.v1.assignment_analytics_router import (router as assignment_analytics_router)

router = APIRouter(prefix="/analytics")

router.include_router(ticket_analytics_router)
router.include_router(performance_metric_router)
router.include_router(ticket_activity_router)
router.include_router(agent_score_router)
router.include_router(assignment_analytics_router)
