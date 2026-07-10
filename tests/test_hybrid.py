import numpy as np
from PIL import Image
from src.encryption.encryption_engine import encrypt_image, decrypt_image

def test_hybrid_engine_round_trip():
    # Test using encryption engine directly on Pillow images
    original_array = np.random.randint(0, 256, (12, 12, 3), dtype=np.uint8)
    image = Image.fromarray(original_array, mode="RGB")
    key = 77777

    # Encrypt via engine in Hybrid mode
    encrypted_image = encrypt_image(image, "hybrid", key)
    assert encrypted_image.mode == "RGB"
    assert encrypted_image.size == (12, 12)
    
    # Verify arrays are modified
    encrypted_array = np.array(encrypted_image)
    assert not np.array_equal(original_array, encrypted_array)

    # Decrypt via engine
    decrypted_image = decrypt_image(encrypted_image, "hybrid", key)
    decrypted_array = np.array(decrypted_image)
    
    # Verify bit-exact reconstruction
    assert np.array_equal(original_array, decrypted_array)
