import numpy as np
from PIL import Image
from src.encryption.encryption_engine import encrypt_image, decrypt_image

def run_round_trip_for_mode(mode: str, algo: str):
    # Setup test dimensions
    width, height = 16, 16
    key = 12345
    
    # Create test array based on mode
    if mode == "RGB":
        arr = np.random.randint(0, 256, (height, width, 3), dtype=np.uint8)
    elif mode == "RGBA":
        # Ensure alpha has varying values to test preservation
        arr = np.random.randint(0, 256, (height, width, 4), dtype=np.uint8)
    else:  # Grayscale "L"
        arr = np.random.randint(0, 256, (height, width), dtype=np.uint8)
        
    image = Image.fromarray(arr, mode=mode)
    
    # Process
    encrypted = encrypt_image(image, algo, key)
    assert encrypted.mode == mode
    assert encrypted.size == (width, height)
    
    # Decrypt
    decrypted = decrypt_image(encrypted, algo, key)
    assert decrypted.mode == mode
    assert decrypted.size == (width, height)
    
    # Verify bit-exact recovery
    decrypted_arr = np.array(decrypted)
    assert np.array_equal(arr, decrypted_arr), f"Failed exact round-trip for {mode} on {algo}"

def test_all_modes_and_algorithms():
    modes = ["RGB", "RGBA", "L"]
    algos = ["pixel_swap", "mathematical", "permutation", "hybrid"]
    for mode in modes:
        for algo in algos:
            run_round_trip_for_mode(mode, algo)

def test_determinism():
    arr = np.random.randint(0, 256, (20, 20, 3), dtype=np.uint8)
    image = Image.fromarray(arr, mode="RGB")
    key = 54321
    
    # Encrypt twice using same key/algo
    enc1 = np.array(encrypt_image(image, "hybrid", key))
    enc2 = np.array(encrypt_image(image, "hybrid", key))
    
    assert np.array_equal(enc1, enc2)

def test_key_difference():
    # Make sure different keys yield different results (non-equivalent keys)
    arr = np.random.randint(0, 256, (20, 20, 3), dtype=np.uint8)
    image = Image.fromarray(arr, mode="RGB")
    
    # Using permutation
    enc_k1 = np.array(encrypt_image(image, "permutation", 100))
    enc_k2 = np.array(encrypt_image(image, "permutation", 200))
    assert not np.array_equal(enc_k1, enc_k2)
    
    # Using math mode (1 and 2, which are non-equivalent modulo 256)
    enc_m1 = np.array(encrypt_image(image, "mathematical", 1))
    enc_m2 = np.array(encrypt_image(image, "mathematical", 2))
    assert not np.array_equal(enc_m1, enc_m2)
