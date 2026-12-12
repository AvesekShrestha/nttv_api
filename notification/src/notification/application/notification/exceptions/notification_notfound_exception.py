from notification.application.shared.application_exception import ApplicationException


class NotificationNotfound(ApplicationException) : 
    def __init__(self, message: str, status=404):
        super().__init__(message, status)
