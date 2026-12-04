from openai import OpenAI
from dataclasses import dataclass, field

from functools import lru_cache
from typing import Literal, Protocol

import cv2, base64
import numpy as np

from src.core.config import settings

def _norm(key: str) -> str: # Normalize category names
    return key.replace("/", "_").replace("-", "_")

_IMAGE_CATEGORIES = {
    "sexual", "violence", "violence_graphic",
    "self_harm", "self_harm_intent", "self_harm_instructions",
}

Verdict = Literal["pass", "uncertain", "fail"]

@dataclass(frozen=True)
class CheckResult:
    check: str
    verdict: Verdict 
    risk: float
    reason: str | None = None
    details: dict = field(default_factory=dict)

class ImageCheck(Protocol):
    name: str
    def run(self, data: bytes) -> CheckResult: ...

class OpenAIModerationCheck:
    name = "openai_moderation"

    def __init__(self) -> None:
        self._client = OpenAI(
            api_key=settings.openai_api_key,
            timeout=15.0,
            max_retries=2
        )

    def run(self, data: bytes) -> CheckResult:
        b64 = base64.b64encode(data).decode()
        response = self._client.moderations.create(
            model=settings.openai_moderation_model,
            input=[{
                "type": "image_url",
                "image_url": {"url": f"data:image/jpeg;base64,{b64}"},
            }],
        )
        result = response.results[0]

        scores = {_norm(k): float(v) for k, v in result.category_scores.model_dump(by_alias=True).items()}
        flags = {_norm(k): bool(v) for k, v in result.categories.model_dump(by_alias=True).items()}

        applied = getattr(result, "category_applied_input_types", None)
        if applied:
            relevant = {_norm(k) for k, types in applied.model_dump(by_alias=True).items() if "image" in types}
        else:
            relevant = _IMAGE_CATEGORIES

        risk = max((scores.get(c, 0.0) for c in relevant), default=0.0)
        provider_flagged = any(flags.get(c, False) for c in relevant)

        if provider_flagged or risk >= settings.nsfw_fail_at:
            verdict: Verdict = "fail"
        elif risk >= settings.nsfw_pass_below:
            verdict = "uncertain"
        else:
            verdict = "pass"

        return CheckResult(
            self.name, verdict, min(1.0, risk),
            None if verdict == "pass" else "inappropriate_image",
            {
                "flagged": provider_flagged,
                "scores": {c: round(scores.get(c, 0.0), 3) for c in sorted(relevant)},
            },
        )
class BlurCheck:
    name = "blur"

    def run(self, data: bytes) -> CheckResult:
        img = cv2.imdecode(np.frombuffer(data, np.uint8), cv2.IMREAD_GRAYSCALE)

        if img is None:
            return CheckResult(self.name, "fail", 1.0, "image_quality", {"error": "unrecognizable"})

        variance = float(cv2.Laplacian(img, cv2.CV_64F).var())
        ok = variance >= settings.blur_min_variance
        risk = max(0.0, min(1.0, 1 - variance / settings.blur_min_variance))

        return CheckResult(
            self.name, "pass" if ok else "fail", risk, None if ok else "image_quality", {"laplacian_var": round(variance, 1)}
        )

class FakeCheck:
    name = "fake"
    def run(self, data: bytes) -> CheckResult:
        v = settings.fake_moderation_verdict
        risk = {"pass": 0.0, "uncertain": 0.5, "fail": 1.0}[v]
        return CheckResult(self.name, v, risk, None if v == "pass" else "inappropriate_image")

@lru_cache
def get_checks() -> list[ImageCheck]:
    if settings.use_fake_moderation:
        return [FakeCheck()]
    return [BlurCheck(), OpenAIModerationCheck()]