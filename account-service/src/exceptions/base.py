class ApplicationException(Exception):
    """Base for every error the app raises on purpose"""

    code="application_error"
    message="Something went wrong"

    def __init__(self, message:str | None = None):
        self.message = message or self.message
        super().__init__(self.message)

class NotFoundError(ApplicationException):
    code = "not_found"
    message = "Resource not found"

class ConflictError(ApplicationException):
    code = "conflict"
    message = "Resource already exists"

class UnauthorizedError(ApplicationException):
    code = "unauthorized"
    message = "Authentication required"

class ForbiddenError(ApplicationException):
    code = "forbidden"
    message = "Access denied"

class TooManyRequestsError(ApplicationException):
    code = "too_many_requests"
    message = "Too many requests. Please try again later."

class BadRequestError(ApplicationException):
    code = "bad_request"
    message = "Invalid data sent"

class ServiceUnavailableError(ApplicationException):
    code = "service_unavailable"
    message = "Server might be down at the moment. Please try again later."

class UnsupportedMediaTypeError(ApplicationException):
    code ="unsupported_media_type"
    message = "Unsupported media type"

class ContentTooLarge(ApplicationException):
    code = "content_too_large"
    message = "Payload exceeded maximum size limit"