from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from typing import Literal
from pydantic import model_validator, SecretStr

PROJECT_ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=PROJECT_ROOT / ".env", extra="ignore")

    storage_local_dir: Path = PROJECT_ROOT / "storage"

    port: int = 8003         # default if .env doesn't set it
    listing_service_url: str

    # Chat
    max_message_length: int = 1000
    
    # Verifying account's JWT
    secret_key: str 
    algorithm: str = "HS256"

    # Firebase
    firebase_project_id: str = ""
    firebase_private_key_id: str = ""
    firebase_client_email: str = ""
    firebase_private_key: SecretStr = SecretStr("")

    @model_validator(mode="after")
    def _require_firebase(self):
        missing = [n for n in ("firebase_project_id", "firebase_private_key_id", "firebase_client_email")
                if not getattr(self, n)]
        if not self.firebase_private_key.get_secret_value():
            missing.append("firebase_private_key")
        if missing:
            raise ValueError(f"Missing Firebase settings: {', '.join(missing)}")
        return self

settings = Settings() # pyright: ignore[reportCallIssue]