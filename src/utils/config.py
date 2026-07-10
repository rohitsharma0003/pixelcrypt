import os
from pathlib import Path

# Calculate project root dynamically
PROJECT_ROOT = Path(__file__).resolve().parent.parent.parent

# Data directories
DATA_DIR = PROJECT_ROOT / "data"
INPUT_DIR = DATA_DIR / "input"
ENCRYPTED_DIR = DATA_DIR / "encrypted"
DECRYPTED_DIR = DATA_DIR / "decrypted"

# Logs directory
LOGS_DIR = PROJECT_ROOT / "logs"

# Assets
CSS_PATH = PROJECT_ROOT / "assets" / "style.css"

def ensure_directories():
    """Ensure all required directories exist."""
    INPUT_DIR.mkdir(parents=True, exist_ok=True)
    ENCRYPTED_DIR.mkdir(parents=True, exist_ok=True)
    DECRYPTED_DIR.mkdir(parents=True, exist_ok=True)
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    (PROJECT_ROOT / "assets").mkdir(parents=True, exist_ok=True)
