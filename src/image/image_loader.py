import os
from pathlib import Path
from PIL import Image, UnidentifiedImageError
from src.utils.logger import logger

SUPPORTED_EXTENSIONS = {".png", ".jpg", ".jpeg", ".bmp"}
SUPPORTED_MODES = {"RGB", "RGBA", "L"}

def validate_and_load_image(file_path: Path) -> Image.Image:
    """
    Validates the file integrity, extensions, dimensions, and modes, 
    and loads the image. Raises clean ValueError exceptions for issues.
    """
    if not file_path.exists():
        logger.error(f"Image load failed: File does not exist at {file_path}")
        raise ValueError(f"The file '{file_path.name}' does not exist.")

    # Check empty file
    if os.path.getsize(file_path) == 0:
        logger.error(f"Image load failed: File {file_path.name} is empty (0 bytes).")
        raise ValueError(f"The file '{file_path.name}' is empty.")

    # Validate file extension
    ext = file_path.suffix.lower()
    if ext not in SUPPORTED_EXTENSIONS:
        logger.error(f"Image load failed: Unsupported extension '{ext}' for file {file_path.name}")
        raise ValueError(
            f"Unsupported file format '{ext}'. Supported formats: {', '.join(SUPPORTED_EXTENSIONS)}"
        )

    # First open to run verify (which only checks integrity without decoding all pixels)
    try:
        with Image.open(file_path) as img:
            img.verify()
        logger.info(f"Integrity check passed (Image.verify()) for file {file_path.name}")
    except UnidentifiedImageError:
        logger.error(f"Image load failed: PIL UnidentifiedImageError for file {file_path.name}")
        raise ValueError(f"The file '{file_path.name}' is not a valid or supported image file.")
    except Exception as e:
        logger.error(f"Image load failed: Integrity error {e} for file {file_path.name}")
        raise ValueError(f"The image file '{file_path.name}' is corrupted or invalid.")

    # Re-open the image because verify() makes the object unusable for further operations
    try:
        img = Image.open(file_path)
        # Force load of pixel data to verify it decodes successfully
        img.load()
    except Exception as e:
        logger.error(f"Image load failed: Decoding error {e} for file {file_path.name}")
        raise ValueError(f"Failed to decode image data for '{file_path.name}'. File may be corrupted.")

    # Validate image dimensions
    width, height = img.size
    if width <= 0 or height <= 0:
        logger.error(f"Image load failed: Invalid dimensions {width}x{height} for file {file_path.name}")
        raise ValueError("Image dimensions must be greater than zero.")

    # Validate image mode
    if img.mode not in SUPPORTED_MODES:
        logger.warning(f"Converting image {file_path.name} from unsupported mode '{img.mode}' to 'RGB'")
        try:
            # Fallback/convert to RGB if it's CMYK or Palette etc. 
            # If we don't want to convert silently, we could raise an error, but converting makes it robust.
            # Wait, the requirement says "Handle image mode carefully... Preserve the image mode where supported... Unsupported image mode..."
            # Let's raise an error for unsupported modes so the user knows, or convert.
            # "For RGB: Manipulate RGB channels. For RGBA: Preserve alpha... For grayscale: intensity. Do not silently remove transparency. Preserve the image mode where supported."
            # So if it's RGBA, RGB, or L, we keep it. If it's something else (like P or CMYK), we raise an error.
            raise ValueError(f"Unsupported image mode '{img.mode}'. Supported modes are RGB, RGBA, and L (Grayscale).")
        except Exception as e:
            if isinstance(e, ValueError):
                raise e
            logger.error(f"Failed to load image mode {img.mode}: {e}")
            raise ValueError(f"Unsupported image mode '{img.mode}'.")

    logger.info(f"Successfully loaded image '{file_path.name}' ({img.mode}, {width}x{height})")
    return img
