from notification.domain.notificiation_events.notification_event_status import NotificationEventStatus
from notification.infrastructure.persistence.sqlalchemy.models.processed_event_model import (
    NotificationEventModel,
)

from notification.domain.notificiation_events.notification_event_aggregate import (
    NotificationEventAggregate,
)


class NotificationEventMapper:

    @staticmethod
    def to_domain(
        model: NotificationEventModel,
    ) -> NotificationEventAggregate:

        return NotificationEventAggregate(
            id=model.id,
            event_id=model.event_id,
            event_type=model.event_type,
            payload=model.payload,
            status=NotificationEventStatus.from_string(model.status),
            attempts=model.attempts,
            last_error=model.last_error,
            next_retry_at=model.next_retry_at,
            created_at=model.created_at,
            processed_at=model.processed_at,
        )

    @staticmethod
    def to_model(
        entity: NotificationEventAggregate,
    ) -> NotificationEventModel:

        return NotificationEventModel(
            id=entity.id,
            event_id=entity.event_id,
            event_type=entity.event_type,
            payload=entity.payload,
            status=entity.status,
            attempts=entity.attempts,
            last_error=entity.last_error,
            next_retry_at=entity.next_retry_at,
            created_at=entity.created_at,
            processed_at=entity.processed_at,
        )
