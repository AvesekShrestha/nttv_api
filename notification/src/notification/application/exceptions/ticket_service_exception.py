from notification.application.shared.application_exception import ApplicationException

class TicketServiceException(ApplicationException) : 
    code = "TICKET_SERVICE_EXCEPTION"

    def __init__(self, message: str, status=500):
        super().__init__(message, status)
