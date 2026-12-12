from notification.domain.notification.notification_aggregate import (
    NotificationAggregate,
)
from notification.infrastructure.persistence.sqlalchemy.models.notification_model import (
    NotificationModel,
)
from notification.domain.notification.notification_type import (
    NotificationType,
)


class NotificationMapper:

    @staticmethod
    def to_model(
        notification: NotificationAggregate,
    ) -> NotificationModel:

        return NotificationModel(
            id=notification.id,
            user_id=notification.user_id,
            title=notification.title,
            message=notification.message,
            notification_type=notification.notification_type.value,
            reference_id=notification.reference_id,
            is_read=notification.is_read,
            read_at=notification.read_at,
            created_at=notification.created_at,
        )

    @staticmethod
    def to_domain(
        model: NotificationModel,
    ) -> NotificationAggregate:


        return NotificationAggregate(
            id=model.id,
            user_id=model.user_id,
            title=model.title,
            message=model.message,
            notification_type=NotificationType(model.notification_type),
            reference_id=model.reference_id,
            is_read=model.is_read,
            read_at=model.read_at,
            created_at=model.created_at,
        )
