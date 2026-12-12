from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from notification.domain.notification.notification_aggregate import (
    NotificationAggregate,
)
from notification.application.interfaces.notification_repository_interface import (
    INotificationRepository,
)
from notification.infrastructure.persistence.sqlalchemy.mappers.notification_mapper import (
    NotificationMapper,
)
from notification.infrastructure.persistence.sqlalchemy.models.notification_model import (
    NotificationModel,
)


class NotificationRepository(INotificationRepository):

    def __init__(self, session: AsyncSession):
        self._session = session

    async def save(
        self,
        notification: NotificationAggregate,
    ) -> None:

        model = NotificationMapper.to_model(notification)

        await self._session.merge(model)

        await self._session.flush()

    async def get_by_id(
        self,
        notification_id: str,
    ) -> NotificationAggregate | None:

        statement = select(NotificationModel).where(
            NotificationModel.id == notification_id,
        )

        result = await self._session.execute(statement)

        model = result.scalar_one_or_none()

        if model is None:
            return None

        return NotificationMapper.to_domain(model)

    async def get_all(
        self,
        user_id: str,
        is_read: bool | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[NotificationAggregate]:

        statement = select(NotificationModel).where(
            NotificationModel.user_id == user_id
        )

        if is_read is not None:
            statement = statement.where(
                NotificationModel.is_read.is_(is_read)
            )

        statement = (
            statement
            .order_by(
                NotificationModel.created_at.desc(),
                NotificationModel.id.desc(),
            )
            .limit(limit)
            .offset(offset)
        )

        result = await self._session.execute(statement)

        models = result.scalars().all()

        return [
            NotificationMapper.to_domain(model)
            for model in models
        ]
