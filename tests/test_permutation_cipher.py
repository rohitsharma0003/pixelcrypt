import numpy as np
import pytest
from src.encryption.permutation_cipher import encrypt_permutation, decrypt_permutation

def test_permutation_round_trip():
    # Create synthetic RGB image (8x8)
    original = np.random.randint(0, 256, (8, 8, 3), dtype=np.uint8)
    key = 4321

    # Encrypt
    encrypted = encrypt_permutation(original, key)
    assert encrypted.shape == original.shape
    assert not np.array_equal(original, encrypted)

    # Decrypt
    decrypted = decrypt_permutation(encrypted, key)
    assert np.array_equal(original, decrypted)

def test_permutation_immutability():
    original = np.random.randint(0, 256, (4, 4, 3), dtype=np.uint8)
    original_backup = original.copy()
    
    _ = encrypt_permutation(original, 999)
    assert np.array_equal(original, original_backup)
