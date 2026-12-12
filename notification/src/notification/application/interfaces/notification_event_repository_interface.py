from abc import ABC, abstractmethod
from datetime import datetime

from notification.domain.notificiation_events.notification_event_aggregate import (
    NotificationEventAggregate
)


class INotificationEventRepository(ABC):

    @abstractmethod
    async def get_by_event_id(
        self,
        event_id: str,
    ) -> NotificationEventAggregate | None:
        pass

    @abstractmethod
    async def add_if_not_exists(
        self,
        event: NotificationEventAggregate,
    ) -> bool:
        pass

    @abstractmethod
    async def claim_pending_events(
        self,
        limit: int,
        now: datetime,
    ) -> list[NotificationEventAggregate]:
        pass

    @abstractmethod
    async def save(
        self,
        event: NotificationEventAggregate,
    ) -> None:
        pass
