from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE)

    port: int = 8001            # default if .env doesn't set it
    account_service_database_url: str
    secret_key: str 

    ##jwt & token
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30
    refresh_token_expire_days: int = 30

    #deepface
    face_model: str = "Facenet512"
    face_detector: str = "opencv"
    face_match_threshold: float = 95.0
    max_verification_attempts_per_day: int = 3

    #id-image
    student_number_pattern: str = r"\b\d{2}\s?[-–—_~]\s?\d{5}\b"
    max_image_bytes: int = 5 * 1024 * 1024  # 5 MB
    allowed_types: set[str] = {"image/jpeg", "image/png"}

    #testing
    use_fake_extractor: bool = False
    fake_student_number: str = "24-00001"
    use_fake_matcher: bool = False       # True = skip the real model (for testing)
    fake_match_score: float = 95.0       # score the fake matcher returns

settings = Settings() # pyright: ignore[reportCallIssue]