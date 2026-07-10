import numpy as np
from src.utils.logger import logger

def encrypt_pixel_swap(pixel_array: np.ndarray, key: int) -> np.ndarray:
    """
    Applies a deterministic pixel swap to a NumPy image array using the key.
    Uses vectorized disjoint swaps to shuffle 100% of the pixels instantly.
    """
    if not isinstance(key, int) or key < 0:
        logger.error(f"Pixel swap failed: Invalid key {key}")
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
    
    # Generate a random permutation of all pixel indices
    indices = rng.permutation(N)
    half = N // 2
    idx1 = indices[:half]
    idx2 = indices[half:2*half]

    logger.info(f"Applying vectorized pixel swaps for {half} index pairs (Key: {key})")

    # Swap index sets
    temp = flat_array[idx1].copy()
    flat_array[idx1] = flat_array[idx2]
    flat_array[idx2] = temp

    return flat_array.reshape(original_shape)

def decrypt_pixel_swap(pixel_array: np.ndarray, key: int) -> np.ndarray:
    """
    Reverses the deterministic pixel swap applied with the same key.
    """
    if not isinstance(key, int) or key < 0:
        logger.error(f"Pixel swap decryption failed: Invalid key {key}")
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

    # Initialize the same deterministic generator
    rng = np.random.default_rng(key)
    
    # Generate the exact same disjoint sets of indices
    indices = rng.permutation(N)
    half = N // 2
    idx1 = indices[:half]
    idx2 = indices[half:2*half]

    logger.info(f"Reversing vectorized pixel swaps for {half} index pairs (Key: {key})")

    # Swapping the same disjoint sets again restores original positions
    temp = flat_array[idx1].copy()
    flat_array[idx1] = flat_array[idx2]
    flat_array[idx2] = temp

    return flat_array.reshape(original_shape)

