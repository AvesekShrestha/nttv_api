import httpx

from notification.application.exceptions.ticket_service_exception import (
    TicketServiceException,
)
from notification.application.shared.ticket_client_interface import (
    ITicketClient,
)
from notification.config.settings import settings
from src.notification.application.shared.assignment_response_dto import AssignmentResponseDTO


class TicketClient(ITicketClient):

    def __init__(self, http_client: httpx.AsyncClient):
        self.http_client = http_client

    def _handle_http_error(self, exc: httpx.HTTPStatusError):
        try:
            error_data = exc.response.json()

            if isinstance(error_data, dict):
                message = error_data.get(
                    "message",
                    error_data.get("detail", "Organization service request failed"),
                )
            else:
                message = str(error_data)

        except ValueError:
            message = exc.response.text or "Organization service request failed"

        raise TicketServiceException(
            message=message,
            status=exc.response.status_code,
        ) from exc


    async def get_assignment_by_id(self, assignment_id: str) -> AssignmentResponseDTO:
        try:
            response = await self.http_client.get(
                f"{settings.ticket_service_url}/assignment/{assignment_id}",
            )

            response.raise_for_status()

            data = AssignmentResponseDTO.model_validate(response.json())
            return data

        except httpx.HTTPStatusError as exc:
            self._handle_http_error(exc)

        except httpx.RequestError as exc:
            raise TicketServiceException(
                message="Unable to communicate with Organization service",
                status=503,
            ) from exc

