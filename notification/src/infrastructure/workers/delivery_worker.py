
import argparse
import asyncio
import logging
import signal

import httpx

from src.application.delivery.queued_delivery_service import (
    QueuedDeliveryService,
)
from src.application.exceptions.delivery_exception import (
    DeliveryClaimLostError,
)
from src.config.settings import settings
from src.infrastructure.clients.recipient_email_client import (
    RecipientEmailClient,
)
from src.infrastructure.persistence.sqlalchemy.database import (
    SessionLocal,
    engine,
)
from src.infrastructure.persistence.sqlalchemy.repositories.delivery_repository import (
    DeliveryRepository,
)
from src.infrastructure.providers.smtp.smtp_email_sender import (
    SmtpEmailSender,
)

logger = logging.getLogger(__name__)


async def process_pending_notifications(
    http_client: httpx.AsyncClient,
    email_sender: SmtpEmailSender,
    stop: asyncio.Event,
    *,
    delivery_id: str | None = None,
) -> int:
    # Recover abandoned claims before processing the queue.
    if delivery_id is None:
        async with SessionLocal() as session:
            recovered = await DeliveryRepository(
                session
            ).recover_stale_claims()

        if recovered:
            logger.warning(
                "Recovered %s abandoned delivery claims",
                recovered,
            )

    processed = 0
    limit = 1 if delivery_id is not None else 50

    # Create the recipient resolver once per batch.
    resolver = RecipientEmailClient(http_client)

    for _ in range(limit):
        if stop.is_set():
            break

        try:
            async with SessionLocal() as session:
                service = QueuedDeliveryService(
                    repository=DeliveryRepository(session),
                    email_resolver=resolver,
                    email_sender=email_sender,
                )

                claimed = await service.deliver_next(
                    delivery_id=delivery_id,
                )

        except DeliveryClaimLostError:
            logger.warning(
                "Delivery claim changed; "
                "skipping stale attempt"
            )
            continue

        if not claimed:
            break

        processed += 1

    return processed


async def run_worker(
    args: argparse.Namespace,
) -> None:
    if settings.delivery_worker_interval <= 0:
        raise ValueError(
            "delivery_worker_interval must be positive"
        )

    async with httpx.AsyncClient(
        base_url=settings.authentication_service_url,
        timeout=settings.authentication_api_timeout_seconds,
        follow_redirects=False,
    ) as client:

        email_sender = SmtpEmailSender(settings)

        stop = asyncio.Event()
        loop = asyncio.get_running_loop()

        installed_signals: list[signal.Signals] = []

        try:
            for sig in (
                signal.SIGINT,
                signal.SIGTERM,
            ):
                loop.add_signal_handler(
                    sig,
                    stop.set,
                )
                installed_signals.append(sig)

            logger.info(
                "Delivery worker started"
            )

            while not stop.is_set():
                processed = (
                    await process_pending_notifications(
                        client,
                        email_sender,
                        stop,
                        delivery_id=args.delivery_id,
                    )
                )

                logger.info(
                    "Processed %s delivery jobs this cycle",
                    processed,
                )

                if args.once:
                    break

                try:
                    await asyncio.wait_for(
                        stop.wait(),
                        timeout=settings.delivery_worker_interval,
                    )
                except TimeoutError:
                    pass

        finally:
            for sig in installed_signals:
                loop.remove_signal_handler(sig)

            logger.info(
                "Delivery worker stopped"
            )


async def main(
    args: argparse.Namespace,
) -> None:
    try:
        await run_worker(args)
    finally:
        await engine.dispose()


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Notification email delivery worker"
    )

    parser.add_argument(
        "--once",
        action="store_true",
        help="Run one batch and exit",
    )

    parser.add_argument(
        "--delivery-id",
        help="Process only this delivery job",
    )

    args = parser.parse_args()

    if (
        args.delivery_id is not None
        and not args.once
    ):
        parser.error(
            "--delivery-id requires --once"
        )

    logging.basicConfig(level=logging.INFO)

    try:
        asyncio.run(main(args))

    except KeyboardInterrupt:
        logger.info(
            "Delivery worker stopped"
        )

    except Exception:
        logger.exception(
            "Delivery worker stopped due to an error"
        )
        raise SystemExit(1)
