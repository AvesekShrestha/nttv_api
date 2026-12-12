from notification.api.routes.v1.notifications import router as notification_router
from fastapi import APIRouter

router = APIRouter()

router.include_router(notification_router, prefix="/notification")


