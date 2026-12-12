from abc import ABC, abstractmethod

from notification.domain.notification.notification_aggregate import (
    NotificationAggregate,
)

class INotificationRepository(ABC):

    @abstractmethod
    async def save(
        self,
        notification: NotificationAggregate,
    ) -> None:
        """Insert or update a notification."""
        raise NotImplementedError

    @abstractmethod
    async def get_by_id(
        self,
        notification_id: str,
    ) -> NotificationAggregate | None:
        """Retrieve a notification belonging to a user."""
        raise NotImplementedError

    @abstractmethod
    async def get_all(
        self,
        user_id: str,
        is_read: bool | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[NotificationAggregate]:
        """Retrieve user notifications with optional read status filtering."""
        raise NotImplementedError
