from io import BytesIO
from PIL import Image, ImageOps


ALLOWED_TYPES = {"image/jpeg", "image/png", "image/webp"}


def preprocess_image(data: bytes) -> Image.Image:
    image = Image.open(BytesIO(data))
    image.draft("RGB", (1024, 1024))  # decode large JPEGs at reduced size to save memory
    image = ImageOps.exif_transpose(image).convert("RGB")
    if image.width < 32 or image.height < 32:
        raise ValueError("Image must be at least 32x32 pixels.")
    return image
