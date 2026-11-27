import asyncio
from functools import lru_cache
from typing import Protocol

import cv2
import numpy as np
from deepface import DeepFace

from src.verification.exceptions import MatcherUnavailableError, NoFaceDetectedError
from src.core.config import settings

class FaceMatcher(Protocol):
    name: str
    async def compare(self, id_image: bytes, selfie: bytes) -> float: ...


class DeepFaceMatcher:
    name = "deepface"

    @staticmethod
    def _decode(data: bytes):
        img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_ANYCOLOR)
        if img is None:
            raise NoFaceDetectedError
        return img

    def _compare_sync(self, id_image: bytes, selfie: bytes) -> float:
        a, b = self._decode(id_image), self._decode(selfie)
        try: 
            result = DeepFace.verify(
                img1_path=a,
                img2_path=b,
                model_name=settings.face_model,
                detector_backend=settings.face_detector,
                enforce_detection=True
            )
        except ValueError as exc:
            raise NoFaceDetectedError() from exc
        
        except Exception as exc:
            raise MatcherUnavailableError() from exc

        # DeepFace returns a DISTANCE (lower = more similar). Convert it to a
        # 0-100 score where the model's own cutoff lands on 90 (1 - 0.1).
        # to be tuned later with real data

        distance, cutoff = result["distance"], result["threshold"]
        return max(0.0, 100.0 * (1 - 0.1 * distance / cutoff))  

    async def compare(self, id_image: bytes, selfie: bytes) -> float:
        # CPU heavy, so it runs in a thread to keep the event loop free
        return await asyncio.to_thread(self._compare_sync, id_image, selfie)

class FakeMatcher:
    name = "fake"

    async def compare(self, id_image: bytes, selfie: bytes) -> float:
        return settings.fake_match_score