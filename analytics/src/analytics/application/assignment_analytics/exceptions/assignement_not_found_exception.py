from analytics.application.shared.application_exception import ApplicationException


class AssignmentNotFound(ApplicationException) :
    def __init__(self, message : str, status : int = 404) : 
        super().__init__(message, status)
