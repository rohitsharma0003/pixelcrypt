import numpy as np
from typing import Dict, Any, Tuple
from src.utils.logger import logger

def calculate_shannon_entropy(pixel_array: np.ndarray) -> float:
    """
    Calculates the real Shannon entropy of a pixel array.
    Uses all active color channels (excluding alpha if present in standard way).
    Wait, the requirement says: "Flatten relevant pixel component values."
    For RGB/RGBA: "For mathematical transformation comparisons: alpha may remain unchanged."
    Should entropy include alpha? Typically, we measure entropy of RGB channels. Let's process the channels that are manipulated.
    If mode is RGBA, we can calculate entropy on the RGB components (the first 3 channels), or on all channels except alpha, or we can just flatten the RGB channels.
    Let's extract RGB channels if there are 3 or 4 channels, or just flatten the array if it's Grayscale.
    Specifically:
    """
    # If the array has 3 dimensions (height, width, channels)
    if len(pixel_array.shape) == 3:
        channels = pixel_array.shape[2]
        if channels in (3, 4):
            # Exclude alpha channel from general RGB entropy calculation to represent color distribution accurately
            arr_to_calc = pixel_array[:, :, :3]
        else:
            arr_to_calc = pixel_array
    else:
        arr_to_calc = pixel_array

    flat = arr_to_calc.flatten()
    total_elements = flat.size
    if total_elements == 0:
        return 0.0

    # Count frequencies of values 0-255
    counts = np.bincount(flat, minlength=256)
    probabilities = counts / total_elements
    # Remove zero probabilities to avoid log2(0)
    probabilities = probabilities[probabilities > 0]
    
    entropy = -np.sum(probabilities * np.log2(probabilities))
    return float(entropy)

def analyze_pixel_array(pixel_array: np.ndarray, mode: str) -> Dict[str, Any]:
    """
    Calculates statistics of a pixel array based on its image mode (RGB, RGBA, L).
    """
    shape = pixel_array.shape
    height, width = shape[0], shape[1]
    total_pixels = height * width
    channels = shape[2] if len(shape) == 3 else 1

    stats = {
        "width": width,
        "height": height,
        "total_pixels": total_pixels,
        "channel_count": channels,
        "image_mode": mode,
    }

    if mode in ("RGB", "RGBA") and channels >= 3:
        r_channel = pixel_array[:, :, 0]
        g_channel = pixel_array[:, :, 1]
        b_channel = pixel_array[:, :, 2]

        stats.update({
            "mean_red": float(np.mean(r_channel)),
            "mean_green": float(np.mean(g_channel)),
            "mean_blue": float(np.mean(b_channel)),
            "std_red": float(np.std(r_channel)),
            "std_green": float(np.std(g_channel)),
            "std_blue": float(np.std(b_channel)),
        })
    elif mode == "L" or channels == 1:
        intensity = pixel_array
        stats.update({
            "mean_intensity": float(np.mean(intensity)),
            "std_intensity": float(np.std(intensity)),
        })

    return stats

def compare_pixel_arrays(array_a: np.ndarray, array_b: np.ndarray) -> Dict[str, Any]:
    """
    Compares two pixel arrays. They must have identical shapes.
    Calculates: Mean Absolute Pixel Difference and Percentage of Changed Pixel Components.
    For RGBA comparisons, we evaluate all components (or explain that A is unchanged).
    """
    if array_a.shape != array_b.shape:
        logger.error(f"Shape mismatch in comparison: {array_a.shape} vs {array_b.shape}")
        raise ValueError(
            f"Exact pixel comparison requires images with identical dimensions, channel count, and array shape. "
            f"Image A shape: {array_a.shape}, Image B shape: {array_b.shape}."
        )

    # Cast to int16 to avoid uint8 wraparound/underflow issues during subtraction
    working_a = array_a.astype(np.int16)
    working_b = array_b.astype(np.int16)

    # Calculate absolute differences
    abs_diff = np.abs(working_a - working_b)
    
    mean_abs_diff = float(np.mean(abs_diff))
    
    # Calculate percentage of changed component values
    # A component is changed if its difference is non-zero
    changed_components = np.count_nonzero(abs_diff)
    total_components = abs_diff.size
    
    pct_changed = (changed_components / total_components) * 100 if total_components > 0 else 0.0

    return {
        "mean_absolute_difference": mean_abs_diff,
        "percentage_changed_components": pct_changed,
        "total_components": total_components,
        "changed_components_count": int(changed_components)
    }
