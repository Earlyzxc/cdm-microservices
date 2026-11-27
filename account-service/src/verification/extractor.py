import asyncio, re, cv2, pytesseract, numpy as np
from typing import Protocol

from src.core.config import settings
from src.verification.exceptions import InvalidImageError, StudentNumberNotFoundError

class StudentNumberExtractor(Protocol):
    async def extract(self, id_image: bytes) -> str: ...

class TesseractExtractor:
    def _extract_sync(self, id_image: bytes) -> str:
        img = cv2.imdecode(np.frombuffer(id_image, np.uint8), cv2.IMREAD_GRAYSCALE)

        if img is None:
            raise InvalidImageError()

        text = pytesseract.image_to_string(img)
        match = re.search(settings.student_number_pattern, text)

        if match is None:
            raise StudentNumberNotFoundError()
        
        return match.group(0)

    async def extract(self, id_image: bytes) -> str:
        return await asyncio.to_thread(self._extract_sync, id_image)

class FakeExtractor:
    async def extract(self, id_image: bytes) -> str:
        return settings.fake_student_number