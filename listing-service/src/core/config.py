from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from typing import Literal

ENV_FILE = Path(__file__).resolve().parents[2] / ".env"
PROJECT_ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=ENV_FILE)

    storage_local_dir: Path = PROJECT_ROOT / "storage"

    port: int = 8002          # default if .env doesn't set it
    listing_service_database_url: str

    # Verifying account's JWT
    secret_key: str 
    algorithm: str = "HS256"

    # Other services
    account_service_url: str = "http://localhost:8001"

    # Image storage
    storage_backend: Literal["local", "b2"] = "local"
    storage_local_dir: Path = PROJECT_ROOT / "storage"
    storage_public_base_url: str = "http://localhost:8002/media"

    # B2 cloud storage
    b2_endpoint: str = ""
    b2_region: str = ""
    b2_bucket_listings: str = ""
    b2_bucket_quarantine: str = ""

    b2_uploader_key_id: str = ""
    b2_uploader_application_key: str = ""
    b2_reader_key_id: str = ""
    b2_reader_application_key: str = ""
    b2_moderator_key_id: str = ""
    b2_moderator_application_key: str = ""
    
    # Images
    max_images_per_listing: int = 5
    max_image_bytes: int = 5 * 1024 * 1024

settings = Settings() # pyright: ignore[reportCallIssue]