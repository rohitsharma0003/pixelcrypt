import numpy as np
from src.utils.logger import logger

def validate_math_key(key: int) -> int:
    """Validates the key and returns its normalized value modulo 256."""
    if not isinstance(key, int) or isinstance(key, bool) or key < 0:
        logger.error(f"Mathematical cipher key validation failed: {key}")
        raise ValueError("Key must be a non-negative integer.")
        
    normalized_key = key % 256
    if normalized_key == 0:
        logger.warning(
            "The selected mathematical key normalizes to 0 modulo 256, "
            "so the mathematical transformation does not change pixel component values."
        )
    return normalized_key

def encrypt_math_pixels(pixel_array: np.ndarray, key: int) -> np.ndarray:
    """
    Applies modular addition (x + k) mod 256 to pixel components.
    For RGBA, preserves alpha channel.
    """
    normalized_key = validate_math_key(key)
    
    # Work on a copy to avoid mutation
    output_array = pixel_array.copy()
    original_shape = output_array.shape

    # Check color channels
    if len(original_shape) == 3:
        height, width, channels = original_shape
        if channels == 4:
            # RGBA: separate RGB and A
            rgb_part = output_array[:, :, :3].astype(np.int16)
            alpha_part = output_array[:, :, 3:]
            
            encrypted_rgb = (rgb_part + normalized_key) % 256
            output_array[:, :, :3] = encrypted_rgb.astype(np.uint8)
            output_array[:, :, 3:] = alpha_part
        elif channels == 3:
            # RGB
            rgb_part = output_array.astype(np.int16)
            encrypted_rgb = (rgb_part + normalized_key) % 256
            output_array = encrypted_rgb.astype(np.uint8)
    else:
        # Grayscale (L)
        intensity_part = output_array.astype(np.int16)
        encrypted_intensity = (intensity_part + normalized_key) % 256
        output_array = encrypted_intensity.astype(np.uint8)

    return output_array

def decrypt_math_pixels(pixel_array: np.ndarray, key: int) -> np.ndarray:
    """
    Reverses modular addition (x - k) mod 256 of pixel components.
    For RGBA, preserves alpha channel.
    """
    normalized_key = validate_math_key(key)
    
    # Work on a copy to avoid mutation
    output_array = pixel_array.copy()
    original_shape = output_array.shape

    # Check color channels
    if len(original_shape) == 3:
        height, width, channels = original_shape
        if channels == 4:
            # RGBA: separate RGB and A
            rgb_part = output_array[:, :, :3].astype(np.int16)
            alpha_part = output_array[:, :, 3:]
            
            decrypted_rgb = (rgb_part - normalized_key) % 256
            output_array[:, :, :3] = decrypted_rgb.astype(np.uint8)
            output_array[:, :, 3:] = alpha_part
        elif channels == 3:
            # RGB
            rgb_part = output_array.astype(np.int16)
            decrypted_rgb = (rgb_part - normalized_key) % 256
            output_array = decrypted_rgb.astype(np.uint8)
    else:
        # Grayscale (L)
        intensity_part = output_array.astype(np.int16)
        decrypted_intensity = (intensity_part - normalized_key) % 256
        output_array = decrypted_intensity.astype(np.uint8)

    return output_array
