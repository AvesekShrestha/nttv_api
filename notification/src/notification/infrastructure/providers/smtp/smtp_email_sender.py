import asyncio
import logging
import smtplib
import ssl

from email.message import EmailMessage

from notification.application.shared.email_sender_interface import EmailSenderInterface
from notification.application.exceptions.smtp_exception import (
    SMTPDeliveryRejected,
    SMTPRejectedPermanently,
)
from notification.config.settings import settings
from notification.infrastructure.providers.smtp.email_template import (
    render_email_html,
)

logger = logging.getLogger(__name__)


class SMTPEmailSender(EmailSenderInterface):

    async def send(self, to: str, subject: str, body: str) -> None:
        await asyncio.to_thread(
            self._send_sync,
            to,
            subject,
            body,
        )

    def _send_sync(self, to: str, subject: str, body: str) -> None:
        message = EmailMessage()

        message["From"] = settings.default_from_email
        message["To"] = to
        message["Subject"] = subject

        message.set_content(body)

        message.add_alternative(
            render_email_html(subject, body),
            subtype="html",
        )

        try:
            with smtplib.SMTP(
                settings.smtp_host,
                settings.smtp_port,
                timeout=10,
            ) as smtp:

                if settings.email_use_tls:
                    smtp.starttls(
                        context=ssl.create_default_context()
                    )

                smtp.login(
                    settings.smtp_email,
                    settings.smtp_password,
                )

                smtp.send_message(message)

        except smtplib.SMTPRecipientsRefused as exc:
            codes = [
                code
                for code, _ in exc.recipients.values()
            ]

            if codes and all(500 <= code < 600 for code in codes):
                raise SMTPRejectedPermanently(
                    "SMTP permanently rejected recipient"
                ) from exc

            raise SMTPDeliveryRejected(
                "SMTP temporarily rejected recipient"
            ) from exc

        except smtplib.SMTPException as exc:
            raise SMTPDeliveryRejected(
                "SMTP delivery failed"
            ) from exc

        except OSError as exc:
            raise SMTPDeliveryRejected(
                "SMTP connection failed"
            ) from exc

