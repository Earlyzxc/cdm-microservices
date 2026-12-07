from functools import lru_cache

from google.cloud.firestore import AsyncClient
from google.oauth2 import service_account

from src.core.config import settings

@lru_cache
def get_firestore() -> AsyncClient:
    info = {
        "type": "service_account",
        "project_id": settings.firebase_project_id,
        "private_key_id": settings.firebase_private_key_id,
        "private_key": settings.firebase_private_key.get_secret_value().replace("\\n", "\n"),
        "client_email": settings.firebase_client_email,
        "token_uri": "https://oauth2.googleapis.com/token",
    }
    credentials = service_account.Credentials.from_service_account_info(info)
    return AsyncClient(project=settings.firebase_project_id, credentials=credentials)