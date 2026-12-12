from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from notification.config.container import container
from notification.infrastructure.persistence.sqlalchemy.database import (
    get_session,
)
from notification.application.notification.dto.notification_request_dto import (
    NotificationRequestDTO,
)
from notification.application.notification.dto.notification_response_dto import (
    NotificationResponseDTO,
)
from notification.application.notification.notification_service_interface import (
    INotificationService,
)

router = APIRouter()


def get_notification_service(
    session: AsyncSession,
) -> INotificationService:
    container.session.override(session)
    return container.notification_service()

@router.get(
    "/",
    response_model=list[NotificationResponseDTO],
)
async def get_notifications(
    user_id: str,
    is_read: bool | None = Query(default=None),
    limit: int = Query(default=20, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    session: AsyncSession = Depends(get_session),
):
    service = get_notification_service(session)

    return await service.get_all(
        user_id=user_id,
        is_read=is_read,
        limit=limit,
        offset=offset,
    )

@router.get(
    "/{notification_id}",
    response_model=NotificationResponseDTO,
)
async def get_notification_by_id(
    notification_id: str,
    session: AsyncSession = Depends(get_session),
):
    service = get_notification_service(session)

    return await service.get_by_id(
        notification_id=notification_id,
    )


@router.patch(
    "/{notification_id}/read",
)
async def mark_notification_as_read(
    notification_id: str,
    session: AsyncSession = Depends(get_session),
):
    service = get_notification_service(session)

    return await service.mark_as_read(
        notification_id=notification_id,
    )
