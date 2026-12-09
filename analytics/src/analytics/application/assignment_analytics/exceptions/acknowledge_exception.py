from analytics.application.shared.application_exception import ApplicationException
class AcknowledgeException(ApplicationException):
    def __init__(self, message: str, status : int = 400):
        super().__init__(message, status)
