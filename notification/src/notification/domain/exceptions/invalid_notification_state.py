from notification.domain.shared.domain_exception import DomainException


class InvalidNotificationStatus(DomainException):
    def __init__(self, message: str, status: int = 400):
        super().__init__(message, status)
