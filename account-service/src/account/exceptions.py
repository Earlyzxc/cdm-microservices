from src.exceptions.base import ConflictError, UnauthorizedError, TooManyRequestsError

class UserAlreadyExistsError(ConflictError):
    code = "user_already_exists"
    message = "Username or phone number already in use"

class InvalidCredentialsError(UnauthorizedError):
    code = "invalid_credentials"
    message = "Invalid username or password"

class VerificationAttemptsExceededError(TooManyRequestsError):
    code = "verification_attempts_exceeded"
    message = "Too many verification attempts. Try again tomorrow."

class InvalidTokenError(UnauthorizedError):
    code = "invalid_token"
    message = "Invalid token"

class TokenExpiredError(UnauthorizedError):
    code = "expired_token"
    message = "Expired token"

class InvalidRefreshToken(UnauthorizedError):
    code = "invalid_refresh_token"
    message = "Invalid or expired refresh token"