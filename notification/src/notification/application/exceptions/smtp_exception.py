from notification.application.shared.application_exception import ApplicationException

class SMTPRejectedPermanently(ApplicationException) : 
    def __init__(self, message: str, status=400):
        super().__init__(message, status)

class SMTPDeliveryRejected(ApplicationException) : 
    def __init__(self, message: str, status=400):
        super().__init__(message, status)
