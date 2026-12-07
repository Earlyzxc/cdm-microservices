from src.exceptions.base import ApplicationException, UnauthorizedError, BadRequestError, UnsupportedMediaTypeError, ContentTooLarge, ForbiddenError, NotFoundError, ServiceUnavailableError

class InvalidTokenError(UnauthorizedError):
    code = "invalid_token"
    message = "Invalid token"

class TokenExpiredError(UnauthorizedError):
    code = "expired_token"
    message = "Expired token"
    
class ListingNotFoundError(BadRequestError):
    code = "listing_not_found"
    message = "Listing not found"