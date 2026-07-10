import numpy as np
import pytest
from src.encryption.mathematical_cipher import encrypt_math_pixels, decrypt_math_pixels

def test_math_cipher_round_trip():
    # Create synthetic RGB image with boundary values
    original = np.array([
        [[0, 1, 250], [255, 128, 64]],
        [[10, 20, 30], [240, 245, 254]]
    ], dtype=np.uint8)
    key = 15

    # Encrypt
    encrypted = encrypt_math_pixels(original, key)
    assert encrypted.shape == original.shape
    
    # Verify values shifted by 15 mod 256
    # 0 + 15 = 15
    # 255 + 15 = 270 % 256 = 14
    assert encrypted[0, 0, 0] == 15
    assert encrypted[0, 1, 0] == 14

    # Decrypt
    decrypted = decrypt_math_pixels(encrypted, key)
    assert np.array_equal(original, decrypted)

def test_math_cipher_alpha_preservation():
    # Create RGBA synthetic image
    original_rgba = np.array([
        [[10, 20, 30, 255], [100, 110, 120, 128]]
    ], dtype=np.uint8)
    key = 50

    encrypted = encrypt_math_pixels(original_rgba, key)
    # R, G, B should change, A must remain unchanged
    assert encrypted[0, 0, 0] == 60
    assert encrypted[0, 0, 3] == 255
    assert encrypted[0, 1, 3] == 128

    decrypted = decrypt_math_pixels(encrypted, key)
    assert np.array_equal(original_rgba, decrypted)

def test_math_cipher_wraparound():
    original = np.array([[255]], dtype=np.uint8)
    # Wrap-around encrypt: 255 + 2 = 257 % 256 = 1
    encrypted = encrypt_math_pixels(original, 2)
    assert encrypted[0, 0] == 1

    # Wrap-around decrypt: 1 - 2 = -1 % 256 = 255
    decrypted = decrypt_math_pixels(encrypted, 2)
    assert decrypted[0, 0] == 255

def test_math_cipher_zero_mod_key():
    original = np.array([[100, 150]], dtype=np.uint8)
    # Key 256 normalizes to 0 mod 256, should not change pixels
    encrypted = encrypt_math_pixels(original, 256)
    assert np.array_equal(original, encrypted)
