from pydantic import ValidationError

from notification.application.shared.event_handler_interface import IEventHandler
from notification.application.shared.id_generator_interface import IIdGenerator
from notification.application.shared.email_sender_interface import EmailSenderInterface

from notification.application.exceptions.kafka_event_exception import (
    MissingRequiredAttributeException,
)

from notification.application.interfaces.notification_repository_interface import (
    INotificationRepository,
)

from notification.domain.events.kafka_event import KafkaEvent
from notification.domain.events.auth.user_created_event import UserCreatedEvent

from notification.domain.notification.notification_aggregate import NotificationAggregate
from notification.domain.notification.notification_type import NotificationType


class UserCreatedHandler(IEventHandler):

    def __init__(
        self,
        id_generator: IIdGenerator,
        email_sender: EmailSenderInterface,
        notification_repository: INotificationRepository,
    ):
        self._id_generator = id_generator
        self._email_sender = email_sender
        self._notification_repository = notification_repository

    @property
    def event_type(self) -> str:
        return "user.created"

    async def handle(self, event: KafkaEvent[dict]) -> None:

        try:
            payload = UserCreatedEvent.model_validate(event.data)

        except ValidationError as e:
            raise MissingRequiredAttributeException(
                f"Required attribute is missing or null in user.created event: {e}"
            ) from e

        subject = "Your Account Verification OTP"

        message = (
            "Your account has been created successfully. "
            "Use the OTP sent to your email address to verify your account."
        )

        # Save notification.
        notification = NotificationAggregate.create(
            id=self._id_generator.generate_random_id(),
            user_id=payload.user_id,
            title="Account Created",
            message=message,
            notification_type=NotificationType.USER_CREATED,
            reference_id=payload.user_id,
        )

        await self._notification_repository.save(notification)

        # Send OTP email.
        await self._email_sender.send(
            to=payload.email,
            subject=subject,
            body=f"""
                Welcome to NTC Ticket Management System!

                Your account has been created successfully.

                Email Verification
                ------------------
                Your OTP is: {payload.otp}

                Please use this OTP to verify your email address.

                If you did not request this account, please ignore this email.
            """,
        )
