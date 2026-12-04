from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from typing import Literal

PROJECT_ROOT = Path(__file__).resolve().parents[2]

class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=PROJECT_ROOT / ".env", extra="ignore")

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
    storage_public_base_url: str = "http://localhost:8002/media"
    use_local_storage: bool = True # Testing, set to false on prod
    storage_local_dir: Path
    image_max_side: int = 1600
    image_jpeg_quality: int = 85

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
    allowed_types: set[str] = {"image/jpeg", "image/png"}
    max_images_per_listing: int = 5
    max_image_bytes: int = 5 * 1024 * 1024

    # Moderation
    blur_min_variance: float = 100.0      # Needs more data
    use_fake_moderation: bool = False
    human_review_enabled: bool = False
    openai_api_key: str
    openai_moderation_model: str = "omni-moderation-latest"
    nsfw_pass_below: float = 0.30      # Below this = pass
    nsfw_fail_at: float = 0.70         # At or above this: fail; in between: uncertain
    fake_moderation_verdict: Literal["pass", "uncertain", "fail"] = "pass"

settings = Settings() # pyright: ignore[reportCallIssue]