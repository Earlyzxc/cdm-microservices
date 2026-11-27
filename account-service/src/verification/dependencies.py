from fastapi import  File, UploadFile
from functools import lru_cache

from src.core.config import settings
from src.verification.extractor import FakeExtractor, TesseractExtractor, StudentNumberExtractor
from src.verification.exceptions import FileTypeError, FileSizeError, EmptyFileError
from src.verification.matcher import FaceMatcher, FakeMatcher, DeepFaceMatcher

@lru_cache
def get_face_matcher() -> FaceMatcher:
    return FakeMatcher() if settings.use_fake_matcher else DeepFaceMatcher()

async def read_image(file: UploadFile) -> bytes:
    if file.content_type not in settings.allowed_types:
        raise FileTypeError()

    data = await file.read()

    if len(data) > settings.max_image_bytes:
        raise FileSizeError()

    if not data:
        raise EmptyFileError()

    return data

@lru_cache
def get_student_number_extractor() -> StudentNumberExtractor:
    return FakeExtractor() if settings.use_fake_extractor else TesseractExtractor()
