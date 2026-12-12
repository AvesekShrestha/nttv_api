import httpx

from notification.application.exceptions.organization_service_exception import (
    OrganizationServiceException,
)
from notification.application.shared.organization_client_interface import (
    IOrganizationClient,
)
from notification.config.settings import settings
from src.notification.application.shared.user_response_dto import UserResponseDTO


class OrganizationClient(IOrganizationClient):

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

        raise OrganizationServiceException(
            message=message,
            status=exc.response.status_code,
        ) from exc


    async def get_user_by_id(self, user_id: str) -> UserResponseDTO:
        try:
            response = await self.http_client.get(
                f"{settings.organization_service_url}/user/{user_id}",
            )

            response.raise_for_status()

            data = UserResponseDTO.model_validate(response.json())
            return data

        except httpx.HTTPStatusError as exc:
            self._handle_http_error(exc)

        except httpx.RequestError as exc:
            raise OrganizationServiceException(
                message="Unable to communicate with Organization service",
                status=503,
            ) from exc

