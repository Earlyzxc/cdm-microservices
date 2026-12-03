from src.exceptions.base import ApplicationException, UnauthorizedError, BadRequestError

class InvalidTokenError(UnauthorizedError):
    code = "invalid_token"
    message = "Invalid token"

class ListingNotFoundError(BadRequestError):
    code = "listing_not_found"
    message = "Listing not found"