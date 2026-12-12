from datetime import datetime

from sqlalchemy.orm import relationship

from notification.application.notification.dto.notification_request_dto import NotificationRequestDTO
from notification.application.notification.dto.notification_response_dto import NotificationResponseDTO
from notification.application.notification.exceptions.notification_notfound_exception import NotificationNotfound
from notification.application.notification.notification_service_interface import INotificationService
from notification.domain.notification.notification_aggregate import NotificationAggregate
from notification.domain.notification.notification_type import NotificationType

from notification.application.interfaces.notification_repository_interface import INotificationRepository

from notification.application.shared.datetime_provider_interface import IDateTimeProvider 
from notification.application.shared.unit_of_work_interface import IUnitOfWork


class NotificationService(INotificationService) : 

    def __init__(
        self,
        notification_repository : INotificationRepository,
        datetime_provider : IDateTimeProvider,
        unit_of_work : IUnitOfWork
    ):
        self._notification_repository = notification_repository
        self._datetime_provider = datetime_provider
        self._unit_of_work = unit_of_work


    async def save(self, payload : NotificationRequestDTO) -> None:

        notification : NotificationAggregate = NotificationAggregate.create(
            id=payload.id,
            user_id=payload.user_id,
            title=payload.title,
            message=payload.message,
            notification_type=NotificationType.from_string(payload.notification_type),
            reference_id=payload.reference_id
        )

        await self._notification_repository.save(notification)

    async def get_by_id(self, notification_id: str) -> NotificationResponseDTO:
        notification : NotificationAggregate | None = await self._notification_repository.get_by_id(notification_id=notification_id)

        if notification is None : 
            raise NotificationNotfound("Notification doesn't exists")

        return self._to_response(notification)

    async def get_all(self, user_id: str, is_read: bool | None = None, limit: int = 20, offset: int = 0) -> list[NotificationResponseDTO]:

        notifications : list[NotificationAggregate] = await self._notification_repository.get_all(
            user_id=user_id,
            is_read=is_read,
            limit=limit,
            offset=offset
        )

        return [
            self._to_response(notification) for notification in notifications
        ]

    async def mark_as_read(self, notification_id: str) -> None:
        now : datetime = self._datetime_provider.now()

        notification : NotificationAggregate | None = await self._notification_repository.get_by_id(notification_id=notification_id)
        if notification is None : raise NotificationNotfound("Notificaiton not found")

        notification.mark_as_read()
        await self._notification_repository.save(notification)
        await self._unit_of_work.commit()

    def _to_response(self, aggregate : NotificationAggregate) -> NotificationResponseDTO : 
        return NotificationResponseDTO.model_validate(aggregate)
