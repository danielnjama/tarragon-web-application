import io
import os

from django.core.files.base import ContentFile
from PIL import Image, ImageOps

MAX_SIDE = 1600  # px. Large enough for full-width screens, small enough to load fast.


def shrink_image(field_file, max_side=MAX_SIDE):
    """Resize and recompress a newly uploaded image.

    Keeps uploads small (faster pages, fewer GB and inodes used on shared hosting).
    Runs only for new uploads; existing files are left alone.
    """
    if not field_file or getattr(field_file, "_committed", True):
        return

    image = Image.open(field_file.file)
    image = ImageOps.exif_transpose(image)

    if image.mode in ("RGBA", "LA", "P"):
        rgba = image.convert("RGBA")
        background = Image.new("RGB", rgba.size, (255, 255, 255))
        background.paste(rgba, mask=rgba.split()[-1])
        image = background
    elif image.mode != "RGB":
        image = image.convert("RGB")

    image.thumbnail((max_side, max_side))

    buffer = io.BytesIO()
    image.save(buffer, format="JPEG", quality=82, optimize=True, progressive=True)

    base = os.path.splitext(os.path.basename(field_file.name))[0]
    field_file.save(f"{base}.jpg", ContentFile(buffer.getvalue()), save=False)
