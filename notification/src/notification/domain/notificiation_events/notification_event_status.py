from enum import StrEnum
from notification.domain.exceptions.invalid_notification_state import InvalidNotificationStatus

class NotificationEventStatus(StrEnum):
    PENDING = "PENDING"
    PROCESSING = "PROCESSING"
    FAILED = "FAILED"
    DEAD_LETTER = "DEAD_LETTER"
    PROCESSED = "PROCESSED"

    @classmethod
    def from_string(cls, value: str) -> NotificationEventStatus:
        try:
            return cls(value.upper())
        except Exception:
            raise InvalidNotificationStatus(
                f"Invalid notification event status: {value}"
            )
