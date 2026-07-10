import sys
import argparse
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from PIL import Image
from src.image.image_loader import validate_and_load_image
from src.encryption.encryption_engine import encrypt_image
from src.utils.metadata import create_metadata, serialize_metadata
from src.utils.config import ensure_directories, ENCRYPTED_DIR
from src.utils.logger import logger

def main():
    parser = argparse.ArgumentParser(
        description="PIXELCRYPT - Reversible Image Encryption CLI Tool"
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Path to the input image file (PNG, JPG, JPEG, BMP)"
    )
    parser.add_argument(
        "--output",
        help="Path to save the encrypted PNG image. If omitted, saves to data/encrypted/"
    )
    parser.add_argument(
        "--algorithm",
        required=True,
        choices=["pixel_swap", "mathematical", "permutation", "hybrid"],
        help="Pixel encryption algorithm"
    )
    parser.add_argument(
        "--key",
        required=True,
        help="Positive integer key for encryption"
    )

    args = parser.parse_args()

    try:
        ensure_directories()
        input_path = Path(args.input)
        
        # Load and validate image
        logger.info(f"CLI encrypt: Loading image from {input_path}")
        image = validate_and_load_image(input_path)

        # Encrypt the image
        encrypted_image = encrypt_image(image, args.algorithm, args.key)

        # Determine output paths
        if args.output:
            output_path = Path(args.output)
            # Force output to end with PNG
            if output_path.suffix.lower() != ".png":
                output_path = output_path.with_suffix(".png")
        else:
            output_name = f"{input_path.stem}_encrypted.png"
            output_path = ENCRYPTED_DIR / output_name

        output_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Save as PNG (lossless)
        logger.info(f"CLI encrypt: Saving encrypted image to {output_path}")
        encrypted_image.save(output_path, format="PNG")

        # Generate and save metadata
        metadata = create_metadata(
            algorithm=args.algorithm,
            original_filename=input_path.name,
            original_format=image.format or "PNG",
            image_mode=image.mode,
            width=image.width,
            height=image.height,
            encrypted_format="PNG"
        )
        metadata_str = serialize_metadata(metadata)
        metadata_path = output_path.with_name(f"{output_path.stem}_metadata.json")
        
        with open(metadata_path, "w", encoding="utf-8") as f:
            f.write(metadata_str)

        # Format algorithm name for output
        algo_name_map = {
            "pixel_swap": "Pixel Swap",
            "mathematical": "Mathematical Pixel Transformation",
            "permutation": "Keyed Pixel Permutation",
            "hybrid": "Hybrid Pixel Mode"
        }
        friendly_algo = algo_name_map.get(args.algorithm, args.algorithm)

        print("\n========================================")
        print("PIXELCRYPT ENCRYPTION COMPLETE")
        print("========================================")
        print(f"Algorithm:   {friendly_algo}")
        print(f"Input:       {input_path.resolve()}")
        print(f"Output:      {output_path.resolve()}")
        print(f"Resolution:  {image.width}x{image.height} ({image.mode})")
        print(f"Metadata:    {metadata_path.resolve()}")
        print("========================================\n")
        
        sys.exit(0)

    except Exception as e:
        logger.error(f"CLI encrypt failed: {e}", exc_info=True)
        print(f"\n[ERROR] PIXELCRYPT Encryption Failed: {e}\n", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
