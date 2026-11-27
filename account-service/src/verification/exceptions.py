from src.exceptions.base import ApplicationException, BadRequestError, ConflictError, TooManyRequestsError, UnsupportedMediaTypeError, ContentTooLarge

class FinishError(ApplicationException):
    code = "verification_error"
    message = "Verification record not found"

class AlreadyVerifiedError(ConflictError):
    code = "already_verified"
    message = "Already verified"

class VerificationAttemptsExceededError(TooManyRequestsError):
    code = "verification_attempts_exceeded"
    message = "Too many verification attempts. Please try again tomorrow."

class MatcherUnavailableError(ApplicationException):
    code = "matcher_unavailable"
    message = "Matcher unavailable. Please try again later."

class InvalidImageError(BadRequestError):
    code = "invalid_image"
    message = "Invalid image. Please try again."

class NoFaceDetectedError(ApplicationException):
    code = "no_face_detected"
    message = "No face detected"

class FileTypeError(UnsupportedMediaTypeError):
    code = "invalid_file_type"
    message = "Only JPEG or PNG are allowed"

class FileSizeError(ContentTooLarge):
    code = "file_size_error"
    message = "Image exceeds the 5 MB limit"

class EmptyFileError(BadRequestError):
    code = "empty_file"
    message = "file can not be empty"

class StudentNumberNotFoundError(BadRequestError):
    code = "student_number_not_found"
    message = "Student number not found. Please try again later."