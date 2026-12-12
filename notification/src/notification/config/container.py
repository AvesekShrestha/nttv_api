import httpx
import datetime

from sqlalchemy.ext.asyncio import AsyncSession
from dependency_injector import containers, providers

from notification.infrastructure.identity.jwt_generator import JWTGenerator
from notification.infrastructure.identity.id_generator import IdGenerator
from notification.infrastructure.identity.datetime_provider import DateTimeProvider

from notification.infrastructure.persistence.sqlalchemy.unit_of_work import UnitOfWork

from notification.infrastructure.persistence.sqlalchemy.repositories.notification_event_repository import NotificationEventRepository
from notification.infrastructure.persistence.sqlalchemy.repositories.notification_repository import NotificationRepository
from notification.infrastructure.providers.smtp.smtp_email_sender import SMTPEmailSender

from notification.application.notification_event.notification_event_service import NotificationEventService
from notification.application.notification.notification_service import NotificationService
from notification.application.handlers.auth.resend_otp_handler import ResendOTPHandler
from notification.application.handlers.auth.user_created_handler import UserCreatedHandler
from notification.application.handlers.ticket.ticket_acknowledged_handler import TicketAcknowledgedHandler
from notification.application.handlers.ticket.ticket_completed_handler import TicketCompletedHandler
from notification.application.handlers.ticket.ticket_breached_handler import SLABreachedHandler
from notification.application.handlers.ticket.ticket_created_handler import TicketCreatedHandler
from notification.application.handlers.ticket.ticket_dispatched_handler import TicketDispatchedHandler
from notification.application.handlers.ticket.ticket_escalated_handler import TicketEscalatedHandler
from notification.application.handlers.ticket.ticket_forwarded_handler import TicketForwardedHandler
from notification.domain.events.auth.otp_resend_event import OTPResendEvent
from notification.infrastructure.clients.organization_client import OrganizationClient
from notification.infrastructure.clients.ticket_client import TicketClient
from notification.infrastructure.messaging.kafka.consumer import EventIngestion
from notification.infrastructure.workers.delivery_worker import EventProcessor
from notification.application.dispatcher.dispatcher import EventDispatcher

from notification.config.settings import settings

class Container(containers.DeclarativeContainer):
    config = providers.Configuration()

    session = providers.Dependency(instance_of=AsyncSession)

    http_client = providers.Singleton(
        httpx.AsyncClient,
        timeout=5.0
    )

    organization_client = providers.Singleton(
        OrganizationClient,
        http_client=http_client
    )

    ticket_client = providers.Singleton(
        TicketClient,
        http_client=http_client
    )

    jwt_generator = providers.Singleton(JWTGenerator)
    id_generator = providers.Singleton(IdGenerator)
    datetime_provider = providers.Singleton(DateTimeProvider)
    unit_of_work = providers.Factory(UnitOfWork, session=session)

    email_sender = providers.Singleton(SMTPEmailSender)

    notification_event_repository = providers.Factory(
        NotificationEventRepository,
        session=session
    )

    notification_repository = providers.Factory(
        NotificationRepository,
        session=session
    )

    notification_event_service = providers.Factory(
        NotificationEventService,
        notification_event_repository=notification_event_repository,
        id_generator=id_generator,
        datetime_provider=datetime_provider,
        unit_of_work=unit_of_work
    )

    notification_service = providers.Factory(
        NotificationService,
        notification_repository=notification_repository,
        datetime_provider=datetime_provider,
        unit_of_work=unit_of_work
    )

    ticket_created_handler = providers.Factory(
        TicketCreatedHandler,
        id_generator=id_generator,
        notification_repository=notification_repository
    )

    ticket_dispatched_handler = providers.Factory(
        TicketDispatchedHandler,
        id_generator=id_generator,
        email_sender=email_sender,
        organization_client=organization_client,
        ticket_client=ticket_client,
        notification_repository=notification_repository
    )

    ticket_acknowledged_handler = providers.Factory(
        TicketAcknowledgedHandler,
        id_generator=id_generator,
        notification_repository=notification_repository
    )

    ticket_forwarded_handler = providers.Factory(
        TicketForwardedHandler,
        id_generator=id_generator,
        email_sender=email_sender,
        organization_client=organization_client,
        notification_repository=notification_repository
    )

    ticket_escalated_handler = providers.Factory(
        TicketEscalatedHandler,
        id_generator=id_generator,
        email_sender=email_sender,
        organization_client=organization_client,
        notification_repository=notification_repository
    )
    sla_breached_handler = providers.Factory(
        SLABreachedHandler,
        id_generator=id_generator,
        email_sender=email_sender,
        organization_client=organization_client,
        ticket_client=ticket_client,
        notification_repository=notification_repository
    )

    ticket_completed_handler = providers.Factory(
        TicketCompletedHandler,
        id_generator=id_generator,
        notification_repository=notification_repository
    )

    user_created_handler = providers.Factory(
        UserCreatedHandler,
        id_generator=id_generator,
        email_sender=email_sender,
        notification_repository=notification_repository
    )

    resend_otp_handler = providers.Factory(
        ResendOTPHandler,
        id_generator=id_generator,
        email_sender=email_sender,
        notification_repository=notification_repository
    )
    event_handlers = providers.List(
        ticket_created_handler,
        ticket_dispatched_handler,
        ticket_acknowledged_handler,
        ticket_forwarded_handler,
        ticket_escalated_handler,
        ticket_completed_handler,
        sla_breached_handler,
        user_created_handler,
        resend_otp_handler
    )

    event_dispatcher = providers.Factory(EventDispatcher, handlers=event_handlers)

    event_ingestion = providers.Factory(
        EventIngestion,
        notification_event_service=notification_event_service,
        unit_of_work=unit_of_work
    )

    event_processor = providers.Factory(
        EventProcessor,
        notification_event_service=notification_event_service,
        event_dispatcher=event_dispatcher,
        unit_of_work=unit_of_work,
    )

container = Container()
