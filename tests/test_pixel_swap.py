import numpy as np
import pytest
from src.encryption.pixel_swap import encrypt_pixel_swap, decrypt_pixel_swap

def test_pixel_swap_round_trip():
    # Create synthetic RGB image (10x10)
    original = np.random.randint(0, 256, (10, 10, 3), dtype=np.uint8)
    key = 98765

    # Encrypt
    encrypted = encrypt_pixel_swap(original, key)
    assert encrypted.shape == original.shape
    assert not np.array_equal(original, encrypted)  # Should swap pixels

    # Decrypt
    decrypted = decrypt_pixel_swap(encrypted, key)
    assert decrypted.shape == original.shape
    assert np.array_equal(original, decrypted)

def test_pixel_swap_immutability():
    original = np.random.randint(0, 256, (5, 5, 3), dtype=np.uint8)
    original_backup = original.copy()
    key = 123
    
    _ = encrypt_pixel_swap(original, key)
    assert np.array_equal(original, original_backup)  # Input must not be mutated

def test_pixel_swap_invalid_keys():
    original = np.random.randint(0, 256, (5, 5, 3), dtype=np.uint8)
    
    with pytest.raises(ValueError):
        encrypt_pixel_swap(original, -5)
    with pytest.raises(ValueError):
        encrypt_pixel_swap(original, "string_key")
