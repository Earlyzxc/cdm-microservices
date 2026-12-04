from dataclasses import dataclass

from src.moderation.checks import CheckResult

@dataclass(frozen=True)
class ImageResult:
    status: str                  
    score: float                 
    reason: str | None
    details: dict

def rate_image(results: list[CheckResult], human_review: bool) -> ImageResult:
    failed = [r for r in results if r.verdict == "fail"]
    uncertain = [r for r in results if r.verdict == "uncertain"]

    if failed:
        status, reason = "rejected", failed[0].reason

    elif uncertain:
        status = "needs_review" if human_review else "rejected" # No humans = fails immedieatly
        reason = uncertain[0].reason

    else:
        status, reason = "approved", None

    return ImageResult(
        status= status,
        score= max(r.risk for r in results),
        reason= reason,
        details= {
            r.check: {"verdict": r.verdict, **r.details} for r in results}
    )

def decide_listing(outcomes: list[ImageResult]) -> tuple[str, str | None]:
    """Combine every image's outcome into the listing's (status, reject_reason)."""
    rejected = [o for o in outcomes if o.status == "rejected"]
    if rejected:
        # rejected_reason can't be none
        return "rejected", rejected[0].reason or "image_quality"
    if any(o.status == "needs_review" for o in outcomes):
        return "needs_review", None
    return "active", None
