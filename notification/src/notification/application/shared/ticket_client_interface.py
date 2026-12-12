from abc import ABC, abstractmethod

from src.notification.application.shared.assignment_response_dto import AssignmentResponseDTO

class ITicketClient(ABC):

    @abstractmethod
    async def get_assignment_by_id(
        self,
        assignment_id: str,
    ) -> AssignmentResponseDTO:
        pass
