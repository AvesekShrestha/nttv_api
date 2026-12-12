from abc import ABC, abstractmethod
from notification.application.shared.user_response_dto import UserResponseDTO


class IOrganizationClient(ABC) : 

    @abstractmethod
    async def get_user_by_id(self, user_id : str) -> UserResponseDTO : 
        pass

