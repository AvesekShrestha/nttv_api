import asyncio
import traceback

from notification.infrastructure.persistence.sqlalchemy.database import session_factory
from notification.config.container import container
from notification.application.shared.application_exception import ApplicationException
from notification.domain.shared.domain_exception import DomainException

async def main() -> None:

    try:
        async with session_factory() as session:

            container.session.override(session)

            try:
                event_processor = container.event_processor()
                print("Starting event processor....")

                await event_processor.start()

            finally:
                container.session.reset_override()

    except (ApplicationException, DomainException) as e:
        print(e.message)

    except Exception as exc:
        print(
            f"Dispatcher failed: {type(exc).__name__}: {exc}"
        )
        traceback.print_exc()


if __name__ == "__main__":
    try:
        asyncio.run(main())

    except KeyboardInterrupt:
        print("Event processor stopped by user")
