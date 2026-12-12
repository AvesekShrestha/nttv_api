from datetime import datetime

from sqlalchemy import select, or_
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from notification.domain.notificiation_events.notification_event_aggregate import (
    NotificationEventAggregate
)
from notification.application.interfaces.notification_event_repository_interface import (
    INotificationEventRepository,
)
from notification.infrastructure.persistence.sqlalchemy.models.processed_event_model import (
    NotificationEventModel,
)
from notification.infrastructure.persistence.sqlalchemy.mappers.notification_event_mapper import NotificationEventMapper


class NotificationEventRepository(INotificationEventRepository):

    def __init__(self, session: AsyncSession):
        self._session = session

    async def get_by_event_id(
        self,
        event_id: str,
    ) -> NotificationEventAggregate | None:

        query = select(NotificationEventModel).where(
            NotificationEventModel.event_id == event_id
        )

        result = await self._session.execute(query)

        model = result.scalar_one_or_none()

        if model is None:
            return None

        return NotificationEventMapper.to_domain(model)

    async def add_if_not_exists(
        self,
        event: NotificationEventAggregate,
    ) -> bool:

        model = NotificationEventMapper.to_model(event)

        statement = (
            insert(NotificationEventModel)
            .values(
                id=model.id,
                event_id=model.event_id,
                event_type=model.event_type,
                payload=model.payload,
                status=model.status,
                attempts=model.attempts,
                last_error=model.last_error,
                next_retry_at=model.next_retry_at,
                created_at=model.created_at,
                processed_at=model.processed_at,
            )
            .on_conflict_do_nothing(
                index_elements=["event_id"]
            )
            .returning(NotificationEventModel.id)
        )

        result = await self._session.execute(statement)

        return result.scalar_one_or_none() is not None

    async def claim_pending_events(
        self,
        limit: int,
        now: datetime,
    ) -> list[NotificationEventAggregate]:

        eligible_conditions = or_(
            NotificationEventModel.status == "PENDING",
            (
                (NotificationEventModel.status == "FAILED")
                & (NotificationEventModel.next_retry_at <= now)
            ),
        )

        query = (
            select(NotificationEventModel)
            .where(eligible_conditions)
            .order_by(NotificationEventModel.created_at.asc())
            .limit(limit)
            .with_for_update(skip_locked=True)
        )

        result = await self._session.execute(query)

        models = result.scalars().all()

        events = []

        for model in models:
            model.status = "PROCESSING"
            model.attempts += 1
            model.last_error = None
            model.next_retry_at = None

            events.append(
                NotificationEventMapper.to_domain(model)
            )

        await self._session.flush()

        return events

    async def save(
        self,
        event: NotificationEventAggregate,
    ) -> None:

        model = NotificationEventMapper.to_model(event)

        await self._session.merge(model)

        await self._session.flush()
