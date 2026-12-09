import secrets
from datetime import UTC, datetime

from analytics.application.shared.id_generator_interface import IIdGenerator


class IdGenerator(IIdGenerator):
    def generate_notification_id(self) -> str:
        timestamp = datetime.now(UTC).strftime("%Y%m%d-%H%M%S")
        random_part = secrets.token_hex(4).upper()

        return f"NOT-{timestamp}-{random_part}"
