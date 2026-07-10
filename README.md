# PIXELCRYPT — Image Encryption & Pixel Manipulation System

> **TAGLINE**: "Transform Pixels. Protect Images."

PIXELCRYPT is an educational, interactive platform designed to demonstrate reversible image obfuscation and encryption via direct pixel array manipulation. Built using Python, NumPy, Pillow, and Streamlit, the application exposes deterministic spatial shuffling and algebraic transformations that can completely scramble an image and restore it bit-for-bit using matching keys.

---

## SkillCraft Cybersecurity Task

- **Problem Statement**: Digital images are represented using numerical pixel values. Reversible transformations can modify pixel values and positions to create an obfuscated representation.
- **Objective**: Develop a simple educational image encryption tool using pixel manipulation and support operations such as swapping pixel values, applying mathematical shifts, and rearranging spatial positions, with the capability to perfectly decrypt and recover the original.

---

## Supported Algorithms

1. **Pixel Swap (`pixel_swap`)**
   - Deterministically swaps coordinate locations of pixel pairs based on a generator seeded by the numeric key.
   - Decryption runs the exact same swaps in **reverse order** to reconstruct the original pixel map.
   - Swaps complete pixels (all channels together) rather than splitting channels.

2. **Mathematical Pixel Transformation (`mathematical`)**
   - Implements modular arithmetic to shift RGB/intensity components:
     $$E(x) = (x + k) \pmod{256}$$
     $$D(x) = (x - k) \pmod{256}$$
   - Pre-processes `uint8` values into `int16` to avoid overflow/underflow wrapping bugs.
   - Keeps the Alpha (transparency) channel intact by default.
   - Detects keys that normalize to 0 mod 256 and alerts the user.

3. **Keyed Pixel Permutation (`permutation`)**
   - Flattens the image array spatially and shuffles the pixel order using a keyed deterministic permutation:
     $$\text{permutation} = \text{rng.permutation}(N)$$
   - Decryption computes the mathematical **inverse permutation** via:
     $$\text{inverse\_permutation} = \text{np.argsort}(\text{permutation})$$
   - Restores the original dimensions exactly.

4. **Hybrid Pixel Mode (`hybrid`)**
   - Combines both ciphers in a stacked pipeline:
     - **Encryption**: Mathematical Shift ➡️ Pixel Permutation
     - **Decryption**: Inverse Permutation ➡️ Reverse Mathematical Shift
   - Executes inverse steps in reverse order to ensure perfect reconstruction.

---

## Technical Specifications

### Image Processing Pipeline
```
[Uploaded Image]
       ↓ (validate & load via Pillow)
[PIL.Image]
       ↓ (convert to NumPy array)
[uint8 Pixel Array]
       ↓ (encrypt: swap, shift, permute)
[Encrypted NumPy Array]
       ↓ (convert back to Image)
[Lossless PNG Output]
```

### Why Encrypted Output Uses PNG
Lossless format validation is a core requirement. **Encrypted and decrypted images are strictly saved as PNG.**
> [!IMPORTANT]
> JPEG and other lossy formats modify pixel values due to frequency compression, which breaks the exact mathematical reversibility of pixel shifts and permutations, preventing correct decryption.

### Shannon Entropy Analysis
Shannon entropy measures the uncertainty/information density in the distribution of pixel intensities:
$$H(X) = -\sum P(x) \log_2 P(x)$$
Higher entropy indicates a more uniform distribution of values (typical of noise-like encrypted images).
> [!NOTE]
> *Shannon entropy measures uncertainty in the distribution of pixel component values. Higher entropy can indicate a more varied distribution, but entropy alone does not prove cryptographic security.*

---

## Project Architecture
```
pixelcrypt/
├── .github/workflows/ci.yml   # GitHub Actions Continuous Integration
├── assets/style.css            # Dark theme CSS variables & style rules
├── data/
│   ├── input/                  # Folder for original images
│   ├── encrypted/              # Target directory for encrypted PNGs + Metadata
│   └── decrypted/              # Target directory for decrypted PNGs
├── scripts/
│   ├── encrypt_image.py        # CLI Image Encryption Script
│   └── decrypt_image.py        # CLI Image Decryption Script
├── src/
│   ├── app/app.py              # Streamlit Web Dashboard
│   ├── encryption/             # Core Cryptographic Engines
│   │   ├── pixel_swap.py
│   │   ├── mathematical_cipher.py
│   │   ├── permutation_cipher.py
│   │   └── encryption_engine.py
│   ├── image/                  # Loader, Analyzer and Compare modules
│   │   ├── image_loader.py
│   │   └── image_analysis.py
│   └── utils/                  # Logger, configs, and json metadata
│       ├── config.py
│       ├── logger.py
│       └── metadata.py
├── tests/                      # Automated test suite
└── Dockerfile, requirements.txt, Makefile, README.md
```

---

## Installation & Windows Setup

Ensure Python 3.12 is installed. To inspect installed Python versions on Windows:
```powershell
py -0
```

1. **Clone the Repository** and navigate to the project directory:
   ```powershell
   cd C:\Users\rohit\.gemini\antigravity\scratch\pixelcrypt
   ```

2. **Create a Virtual Environment** using Python 3.12:
   ```powershell
   py -3.12 -m venv .venv
   ```

3. **Activate the Environment**:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```

4. **Upgrade Package Managers and Install Requirements**:
   ```powershell
   python -m pip install --upgrade pip setuptools wheel
   pip install -r requirements.txt
   ```

---

## Execution Guidelines

### Running the Streamlit App
Launch the interactive web portal locally:
```powershell
streamlit run src/app/app.py
```

### CLI Encryption Tool
Encrypt any local image file:
```powershell
python scripts/encrypt_image.py --input data/input/photo.jpg --algorithm hybrid --key 12345
```
- If `--output` is omitted, it saves to `data/encrypted/photo_encrypted.png` and generates metadata file `data/encrypted/photo_encrypted_metadata.json`.

### CLI Decryption Tool
Decrypt your image:
```powershell
python scripts/decrypt_image.py --input data/encrypted/photo_encrypted.png --algorithm hybrid --key 12345
```
- Use the `--metadata` flag to parse encryption settings automatically:
  ```powershell
  python scripts/decrypt_image.py --input data/encrypted/photo_encrypted.png --key 12345 --metadata data/encrypted/photo_encrypted_metadata.json
  ```

---

## Automated Verification

Run tests using Pytest with synthetic image arrays (requires no external files):
```powershell
python -m pytest -q
```

---

## Docker Build & Deployment

Build and run inside a container:
```powershell
docker build -t pixelcrypt .
docker run -p 8501:8501 pixelcrypt
```

---

## Security Limitations
> [!WARNING]
> This project is designed for **educational demonstrations only**. Direct pixel manipulation is vulnerable to statistical cryptanalysis (such as histogram attack, known-plaintext cryptanalysis, and correlation tests). It **does not** provide secure cryptographic encryption. For production data protection, always utilize standard secure libraries like `cryptography` implementing **AES-256** (with GCM or CBC-HMAC modes).

---

## Author
Senior Developer Portfolio Project.
"# pixelcrypt" 
