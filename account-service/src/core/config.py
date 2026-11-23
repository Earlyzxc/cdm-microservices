from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE)

    port: int = 8001            # default if .env doesn't set it
    account_service_database_url: str
    secret_key: str 

    ##jwt
    algorithm: str = "HS256"
    access_token_expire_minutes: int = 30

    refresh_token_expire_days: int = 30

settings = Settings() # pyright: ignore[reportCallIssue]