import secrets
from threading import Lock
from typing import BinaryIO

from PIL import Image, ImageOps

from app.config import settings

SIZES = (480, 960, 1920)
MAX_HEIGHT = 16_383
MAX_PIXELS = 50_000_000

one_at_a_time = Lock()


class BadPicture(Exception):
    pass


def widths(width: int) -> list[int]:
    return [size for size in SIZES if size < width] + [width]


def open_picture(source: BinaryIO) -> Image.Image:
    try:
        picture = Image.open(source, formats=("JPEG", "PNG", "WEBP"))
        if picture.width * picture.height > MAX_PIXELS:
            raise Image.DecompressionBombError
        ImageOps.exif_transpose(picture, in_place=True)
    except Image.DecompressionBombError as error:
        raise BadPicture("The picture is larger than 50 megapixels, make it smaller") from error
    except (OSError, SyntaxError, ValueError) as error:
        raise BadPicture("This is not a JPG, PNG or WebP picture, or it is damaged") from error
    return picture


def save_picture(source: BinaryIO) -> tuple[str, int, int]:
    with one_at_a_time:
        picture = open_picture(source)
        profile = None if picture.mode == "CMYK" else picture.info.get("icc_profile")
        mode = "RGBA" if picture.has_transparency_data else "RGB"
        if picture.mode != mode:
            picture = picture.convert(mode)

        scale = min(1, SIZES[-1] / picture.width, MAX_HEIGHT / picture.height)
        width, height = (max(1, round(side * scale)) for side in picture.size)
        file = secrets.token_hex(8)
        settings.media_dir.mkdir(exist_ok=True)
        for size in widths(width):
            smaller = picture.resize((size, max(1, round(height * size / width))))
            smaller.save(
                settings.media_dir / f"{file}-{size}.webp", quality=85, icc_profile=profile
            )
    return file, width, height


def delete_picture(file: str) -> None:
    for path in settings.media_dir.glob(f"{file}-*.webp"):
        path.unlink()
