from datetime import datetime, timezone
from typing import Optional

from notification.domain.shared.aggregate import AggregrateRoot
from notification.domain.notification.notification_type import (
    NotificationType,
)


class NotificationAggregate(AggregrateRoot[str]):

    def __init__(
        self,
        id: str,
        user_id: str,
        title: str,
        message: str,
        notification_type: NotificationType,
        reference_id: Optional[str] = None,
        is_read: bool = False,
        read_at: Optional[datetime] = None,
        created_at: Optional[datetime] = None,
    ):
        self._id = id
        self._user_id = user_id
        self._title = title
        self._message = message
        self._notification_type = notification_type
        self._reference_id = reference_id
        self._is_read = is_read
        self._read_at = read_at
        self._created_at = created_at or datetime.now(timezone.utc)

    @classmethod
    def create(
        cls,
        id: str,
        user_id: str,
        title: str,
        message: str,
        notification_type: NotificationType,
        reference_id: Optional[str] = None,
    ) -> "NotificationAggregate":

        return cls(
            id=id,
            user_id=user_id,
            title=title,
            message=message,
            notification_type=notification_type,
            reference_id=reference_id,
        )

    @property
    def id(self) -> str:
        return self._id

    @property
    def user_id(self) -> str:
        return self._user_id

    @property
    def title(self) -> str:
        return self._title

    @property
    def message(self) -> str:
        return self._message

    @property
    def notification_type(self) -> NotificationType:
        return self._notification_type

    @property
    def reference_id(self) -> Optional[str]:
        return self._reference_id

    @property
    def is_read(self) -> bool:
        return self._is_read

    @property
    def read_at(self) -> Optional[datetime]:
        return self._read_at

    @property
    def created_at(self) -> datetime:
        return self._created_at

    def mark_as_read(self, now: Optional[datetime] = None) -> None:
        if self._is_read:
            return

        self._is_read = True
        self._read_at = now or datetime.now(timezone.utc)
