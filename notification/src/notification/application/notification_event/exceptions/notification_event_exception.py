from notification.application.shared.application_exception import ApplicationException
    
class EventAlreadyExists(ApplicationException) : 
    def __init__(self, message: str, status=400):
        super().__init__(message, status)

class EventNotFound(ApplicationException) : 
    def __init__(self, message: str, status=404):
        super().__init__(message, status)
