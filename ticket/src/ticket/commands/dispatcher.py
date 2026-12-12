import asyncio
import logging
import traceback

from ticket.application.shared.application_exception import ApplicationException
from ticket.config.container import container
from ticket.domain.shared.domain_exception import DomainException
from ticket.infrastructure.persistence.sqlalchemy.database import session_factory


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)

logger = logging.getLogger(__name__)


async def main() -> None:

    logger.info("Starting ticket dispatcher process...")

    try:
        logger.info("Creating database session...")

        async with session_factory() as session:

            logger.info("Database session created successfully.")

            container.session.override(session)
            logger.info("Dependency injection session overridden.")

            try:
                logger.info("Initializing Kafka dispatcher...")

                dispatcher = container.dispatcher()

                logger.info("Kafka dispatcher initialized successfully.")

                logger.info("Starting Kafka dispatcher consumer...")

                await dispatcher.start()

            finally:
                container.session.reset_override()
                logger.info("Dependency injection session override reset.")

    except (ApplicationException, DomainException) as e:
        logger.exception("Dispatcher application/domain error: %s", e.message)

    except Exception as exc:
        logger.error(
            "Dispatcher failed: %s: %s",
            type(exc).__name__,
            exc,
        )
        logger.error(traceback.format_exc())

    finally:
        logger.info("Ticket dispatcher process exiting.")


if __name__ == "__main__":
    logger.info("Dispatcher entry point reached.")

    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Dispatcher stopped by user.")

