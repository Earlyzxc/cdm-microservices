from io import BytesIO

from PIL import Image, ImageOps

from pillow_heif import register_heif_opener

from src.core.config import settings
from src.listing.exceptions import InvalidImageError

register_heif_opener()
Image.MAX_IMAGE_PIXELS = 100_000_000

def normalize_image(data: bytes) -> bytes:
    """Decode, fix orientation, strip metadata, shrink, and re-encode as JPEG."""
    try:
        with Image.open(BytesIO(data)) as img:
            img = ImageOps.exif_transpose(img)      # Apply rotation BEFORE metadata is dropped

            if img.mode in ("RGBA", "LA", "P") or "transparency" in img.info:
                # Flatten transparency onto white instead of black
                bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
                img = Image.alpha_composite(bg, img.convert("RGBA")).convert("RGB")

            else:
                img = img.convert("RGB")                # Drops alpha and palette modes

            img.thumbnail((settings.image_max_side, settings.image_max_side))
            out = BytesIO()
            img.save(out, format="JPEG", quality=settings.image_jpeg_quality)
            return out.getvalue()
        
    except Exception as exc:
        raise InvalidImageError() from exc