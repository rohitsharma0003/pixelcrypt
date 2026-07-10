import json
from datetime import datetime
from typing import Dict, Any, Optional
from src.utils.logger import logger

METADATA_VERSION = "1.0"

def create_metadata(
    algorithm: str,
    original_filename: str,
    original_format: str,
    image_mode: str,
    width: int,
    height: int,
    encrypted_format: str = "PNG"
) -> Dict[str, Any]:
    """Generates standard metadata dictionary for an encrypted image."""
    metadata = {
        "version": METADATA_VERSION,
        "algorithm": algorithm,
        "original_filename": original_filename,
        "original_format": original_format,
        "image_mode": image_mode,
        "width": width,
        "height": height,
        "encrypted_format": encrypted_format,
        "created_at": datetime.now().isoformat()
    }
    logger.info(f"Metadata created for file {original_filename} using {algorithm}")
    return metadata

def serialize_metadata(metadata: Dict[str, Any]) -> str:
    """Serializes metadata to a JSON string."""
    # Ensure no keys exist in the metadata
    for forbidden_key in ["key", "encryption_key", "decryption_key", "password", "secret"]:
        if forbidden_key in metadata:
            metadata.pop(forbidden_key)
            logger.warning(f"Removed sensitive key '{forbidden_key}' from metadata before serialization.")
    
    return json.dumps(metadata, indent=2)

def parse_metadata(metadata_str: str) -> Dict[str, Any]:
    """Parses metadata from a JSON string."""
    try:
        data = json.loads(metadata_str)
        if not isinstance(data, dict):
            raise ValueError("Metadata must be a JSON object.")
        return data
    except json.JSONDecodeError as e:
        logger.error(f"Failed to parse metadata JSON: {e}")
        raise ValueError("Invalid JSON format for metadata.")

def validate_metadata(metadata: Dict[str, Any]) -> bool:
    """Validates if metadata contains all required fields and correct formats."""
    required_fields = {
        "version": str,
        "algorithm": str,
        "original_filename": str,
        "original_format": str,
        "image_mode": str,
        "width": int,
        "height": int,
        "encrypted_format": str,
        "created_at": str
    }
    
    for field, expected_type in required_fields.items():
        if field not in metadata:
            logger.error(f"Metadata validation failed: missing field '{field}'")
            return False
        
        # Specific check for numeric types representing dimension
        if expected_type == int:
            if not isinstance(metadata[field], (int, float)) or isinstance(metadata[field], bool):
                logger.error(f"Metadata validation failed: field '{field}' is not a number")
                return False
            metadata[field] = int(metadata[field])  # Cast in case it was loaded as float
        elif not isinstance(metadata[field], expected_type):
            logger.error(f"Metadata validation failed: field '{field}' is of type {type(metadata[field])}, expected {expected_type}")
            return False
            
    # Check for forbidden fields
    for forbidden_key in ["key", "encryption_key", "decryption_key", "password", "secret"]:
        if forbidden_key in metadata:
            logger.error(f"Metadata validation failed: metadata contains sensitive key '{forbidden_key}'")
            return False

    return True
