import numpy as np
from src.utils.logger import logger

def encrypt_permutation(pixel_array: np.ndarray, key: int) -> np.ndarray:
    """
    Applies a deterministic pixel position permutation using the key.
    Flattens spatial dimensions while keeping pixel channel values together.
    """
    if not isinstance(key, int) or key < 0:
        logger.error(f"Permutation failed: Invalid key {key}")
        raise ValueError("Key must be a non-negative integer.")

    # Work on a copy to preserve immutability
    output_array = pixel_array.copy()
    original_shape = output_array.shape

    if len(original_shape) == 3:
        height, width, channels = original_shape
        N = height * width
        flat_array = output_array.reshape(N, channels)
    else:
        height, width = original_shape
        N = height * width
        flat_array = output_array.reshape(N)

    # Initialize deterministic generator
    rng = np.random.default_rng(key)
    permutation = rng.permutation(N)

    logger.info(f"Applying permutation for encryption (N={N}, Key={key})")

    # Apply permutation
    encrypted_flat = flat_array[permutation]

    return encrypted_flat.reshape(original_shape)

def decrypt_permutation(pixel_array: np.ndarray, key: int) -> np.ndarray:
    """
    Reverses the deterministic pixel position permutation using the same key.
    """
    if not isinstance(key, int) or key < 0:
        logger.error(f"Permutation decryption failed: Invalid key {key}")
        raise ValueError("Key must be a non-negative integer.")

    # Work on a copy
    output_array = pixel_array.copy()
    original_shape = output_array.shape

    if len(original_shape) == 3:
        height, width, channels = original_shape
        N = height * width
        flat_array = output_array.reshape(N, channels)
    else:
        height, width = original_shape
        N = height * width
        flat_array = output_array.reshape(N)

    # Regenerate the exact same permutation using same key and size
    rng = np.random.default_rng(key)
    permutation = rng.permutation(N)

    logger.info(f"Reversing permutation for decryption (N={N}, Key={key})")

    # Create inverse permutation
    inverse_permutation = np.argsort(permutation)

    # Apply inverse permutation to recover original ordering
    decrypted_flat = flat_array[inverse_permutation]

    return decrypted_flat.reshape(original_shape)
