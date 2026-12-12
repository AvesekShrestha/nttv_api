from enum import StrEnum

from notification.domain.exceptions.invalid_request_exception import InvalidNotificationType


class NotificationType(StrEnum):

    TICKET_CREATED = "TICKET_CREATED"
    TICKET_ASSIGNED = "TICKET_ASSIGNED"
    TICKET_FORWARDED = "TICKET_FORWARDED"
    TICKET_ESCALATED = "TICKET_ESCALATED"
    TICKET_ACKNOWLEDGED = "TICKET_ACKNOWLEDGED"
    TICKET_RESOLVED = "TICKET_RESOLVED"
    SLA_BREACHED = "SLA_BREACHED"
    USER_CREATED = "USER_CREATED"
    OTP_RESEND = "OTP_RESEND"

    @classmethod
    def from_string(cls, value: str) -> "NotificationType":
        try:
            return cls(value)
        except ValueError:
            raise InvalidNotificationType(
                f"Invalid notification type: {value}"
            )
