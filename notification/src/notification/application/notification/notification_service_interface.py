from abc import ABC, abstractmethod

from notification.domain.notification.notification_aggregate import (
    NotificationAggregate,
)
from notification.application.notification.dto.notification_request_dto import NotificationRequestDTO
from notification.application.notification.dto.notification_response_dto import NotificationResponseDTO

class INotificationService(ABC):

    @abstractmethod
    async def save(
        self,
        payload : NotificationRequestDTO
    ) -> None:
        pass

    @abstractmethod
    async def get_by_id(
        self,
        notification_id: str,
    ) -> NotificationResponseDTO :
        pass

    @abstractmethod
    async def get_all(
        self,
        user_id: str,
        is_read: bool | None = None,
        limit: int = 20,
        offset: int = 0,
    ) -> list[NotificationResponseDTO]:
        pass

    @abstractmethod
    async def mark_as_read(self, notification_id : str) -> None : 
        pass
