import numpy as np
from PIL import Image
from typing import Tuple, Dict, Any, Union
from src.utils.logger import logger
from src.encryption.pixel_swap import encrypt_pixel_swap, decrypt_pixel_swap
from src.encryption.mathematical_cipher import encrypt_math_pixels, decrypt_math_pixels, validate_math_key
from src.encryption.permutation_cipher import encrypt_permutation, decrypt_permutation

SUPPORTED_ALGORITHMS = {"pixel_swap", "mathematical", "permutation", "hybrid"}

def validate_key(key: Any) -> int:
    """
    Validates that the key is a valid integer >= 0.
    Rejects negatives, floats, blank keys, and non-numeric values.
    """
    if key is None or (isinstance(key, str) and not key.strip()):
        logger.error("Key validation failed: Key is empty or blank.")
        raise ValueError("Key cannot be empty or blank.")
        
    try:
        # Check if float or boolean masquerading as int
        if isinstance(key, bool):
            raise TypeError()
            
        # If it's a string, try converting to float first, then check if it's a whole number
        if isinstance(key, str):
            # Attempt parsing as float, then check if it's integer
            val_float = float(key)
            if not val_float.is_integer():
                raise TypeError()
            val = int(val_float)
        else:
            if isinstance(key, float):
                # Reject actual float objects (e.g. 1.0 or 1.5)
                raise TypeError()
            val = int(key)
            
        if val < 0:
            raise ValueError("Key must be a positive integer or zero.")
        return val
    except (ValueError, TypeError, OverflowError):
        logger.error(f"Key validation failed: Key must be a non-negative integer. Got: {key}")
        raise ValueError("Key must be a non-negative integer (e.g., 0, 1, 12345).")

def validate_algorithm(algorithm: str) -> str:
    """Validates that the algorithm is supported."""
    if algorithm not in SUPPORTED_ALGORITHMS:
        logger.error(f"Algorithm validation failed: Unsupported algorithm '{algorithm}'")
        raise ValueError(
            f"Unsupported algorithm '{algorithm}'. Supported: {', '.join(SUPPORTED_ALGORITHMS)}"
        )
    return algorithm

def encrypt_image(image: Image.Image, algorithm: str, key: Any) -> Image.Image:
    """
    Central entry point for image encryption.
    Converts Pillow image to NumPy, applies the algorithm, and returns a Pillow image.
    """
    # 1. Validate inputs
    if not isinstance(image, Image.Image):
        raise ValueError("Input must be a valid PIL Image.")
        
    algo = validate_algorithm(algorithm)
    valid_key = validate_key(key)

    logger.info(f"Starting encryption using algorithm '{algo}' (Key: [REDACTED])")

    # 2. Check and log key modulo 256 for mathematical modes
    if algo in ("mathematical", "hybrid"):
        # This will trigger a warning if key % 256 == 0
        validate_math_key(valid_key)

    # 3. Convert Pillow Image to NumPy Array
    pixel_array = np.array(image)
    mode = image.mode

    # 4. Route to the correct algorithm
    if algo == "pixel_swap":
        encrypted_array = encrypt_pixel_swap(pixel_array, valid_key)
    elif algo == "mathematical":
        encrypted_array = encrypt_math_pixels(pixel_array, valid_key)
    elif algo == "permutation":
        encrypted_array = encrypt_permutation(pixel_array, valid_key)
    elif algo == "hybrid":
        # Step 1: Mathematical Pixel Transformation
        math_array = encrypt_math_pixels(pixel_array, valid_key)
        # Step 2: Keyed Pixel Permutation
        encrypted_array = encrypt_permutation(math_array, valid_key)
    else:
        raise ValueError(f"Unimplemented algorithm: {algo}")

    # 5. Convert NumPy array back to Pillow Image
    encrypted_image = Image.fromarray(encrypted_array, mode=mode)
    logger.info("Encryption completed successfully.")
    
    return encrypted_image

def decrypt_image(image: Image.Image, algorithm: str, key: Any) -> Image.Image:
    """
    Central entry point for image decryption.
    Converts Pillow image to NumPy, applies reverse algorithm, and returns a Pillow image.
    """
    # 1. Validate inputs
    if not isinstance(image, Image.Image):
        raise ValueError("Input must be a valid PIL Image.")
        
    algo = validate_algorithm(algorithm)
    valid_key = validate_key(key)

    logger.info(f"Starting decryption using algorithm '{algo}' (Key: [REDACTED])")

    # 2. Convert Pillow Image to NumPy Array
    pixel_array = np.array(image)
    mode = image.mode

    # 3. Route to the correct reverse algorithm
    if algo == "pixel_swap":
        decrypted_array = decrypt_pixel_swap(pixel_array, valid_key)
    elif algo == "mathematical":
        decrypted_array = decrypt_math_pixels(pixel_array, valid_key)
    elif algo == "permutation":
        decrypted_array = decrypt_permutation(pixel_array, valid_key)
    elif algo == "hybrid":
        # Step 1: Reverse Pixel Permutation
        unpermuted_array = decrypt_permutation(pixel_array, valid_key)
        # Step 2: Reverse Mathematical Pixel Transformation
        decrypted_array = decrypt_math_pixels(unpermuted_array, valid_key)
    else:
        raise ValueError(f"Unimplemented algorithm: {algo}")

    # 4. Convert NumPy array back to Pillow Image
    decrypted_image = Image.fromarray(decrypted_array, mode=mode)
    logger.info("Decryption completed successfully.")
    
    return decrypted_image
