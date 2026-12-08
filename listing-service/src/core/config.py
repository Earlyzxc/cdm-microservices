from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path
from typing import Literal
from pydantic import model_validator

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
    storage_backend: Literal["local", "b2"] = "b2"
    storage_public_base_url: str = "http://localhost:8002/media"
    use_local_storage: bool = False # Testing, set to false on prod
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
    allowed_types: set[str] = {"image/jpeg", "image/png", "image/heic", "image/heif"}
    max_images_per_listing: int = 5
    max_image_bytes: int = 5 * 1024 * 1024

    # Moderation
    blur_min_variance: float = 100.0      # Needs more data
    use_fake_moderation: bool = True
    human_review_enabled: bool = False
    openai_api_key: str
    openai_moderation_model: str = "omni-moderation-latest"
    nsfw_pass_below: float = 0.30      # Below this = pass
    nsfw_fail_at: float = 0.70         # At or above this: fail; in between: uncertain
    fake_moderation_verdict: Literal["pass", "uncertain", "fail"] = "pass"

    @model_validator(mode="after")
    def _validate(self):
        if self.blur_min_variance <= 0:
            raise ValueError("blur_min_variance must be > 0")
        if self.nsfw_pass_below >= self.nsfw_fail_at:
            raise ValueError("nsfw_pass_below must be < nsfw_fail_at")
        if not self.use_fake_moderation and not self.openai_api_key:
            raise ValueError("openai_api_key is required unless use_fake_moderation is on")
        if self.storage_backend == "b2":
            needed = [
                "b2_endpoint", "b2_region", "b2_bucket_listings", "b2_bucket_quarantine",
                "b2_uploader_key_id", "b2_uploader_application_key",
                "b2_reader_key_id", "b2_reader_application_key",
                "b2_moderator_key_id", "b2_moderator_application_key",   # moderation runs in-process for now
            ]
            missing = [n for n in needed if not getattr(self, n)]
            if missing:
                raise ValueError(f"STORAGE_BACKEND=b2 but missing: {', '.join(missing)}")
            if not self.b2_endpoint.startswith("https://"):
                raise ValueError("b2_endpoint must start with https://")
        return self
    
settings = Settings() # pyright: ignore[reportCallIssue]