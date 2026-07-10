import sys
import argparse
from pathlib import Path

# Add project root to sys.path
PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.append(str(PROJECT_ROOT))

from PIL import Image
from src.image.image_loader import validate_and_load_image
from src.encryption.encryption_engine import decrypt_image
from src.utils.metadata import parse_metadata, validate_metadata
from src.utils.config import ensure_directories, DECRYPTED_DIR
from src.utils.logger import logger

def main():
    parser = argparse.ArgumentParser(
        description="PIXELCRYPT - Reversible Image Decryption CLI Tool"
    )
    parser.add_argument(
        "--input",
        required=True,
        help="Path to the encrypted PNG image file"
    )
    parser.add_argument(
        "--output",
        help="Path to save the decrypted PNG image. If omitted, saves to data/decrypted/"
    )
    parser.add_argument(
        "--algorithm",
        choices=["pixel_swap", "mathematical", "permutation", "hybrid"],
        help="Pixel decryption algorithm. Optional if --metadata is provided."
    )
    parser.add_argument(
        "--key",
        required=True,
        help="Positive integer key for decryption"
    )
    parser.add_argument(
        "--metadata",
        help="Path to the metadata JSON file"
    )

    args = parser.parse_args()

    try:
        ensure_directories()
        input_path = Path(args.input)
        
        # Load and validate encrypted image
        logger.info(f"CLI decrypt: Loading encrypted image from {input_path}")
        image = validate_and_load_image(input_path)

        # Handle Metadata if provided
        algorithm = args.algorithm
        if args.metadata:
            metadata_path = Path(args.metadata)
            logger.info(f"CLI decrypt: Loading metadata from {metadata_path}")
            if not metadata_path.exists():
                raise FileNotFoundError(f"Metadata file not found: {metadata_path}")
            
            with open(metadata_path, "r", encoding="utf-8") as f:
                meta_content = f.read()
            
            metadata = parse_metadata(meta_content)
            if not validate_metadata(metadata):
                raise ValueError("Metadata file failed validation.")
            
            # Auto-select/verify algorithm
            meta_algo = metadata.get("algorithm")
            if algorithm and algorithm != meta_algo:
                logger.warning(
                    f"CLI decrypt: Specified algorithm '{algorithm}' differs from "
                    f"metadata algorithm '{meta_algo}'. Using metadata algorithm '{meta_algo}'."
                )
            algorithm = meta_algo

            # Verify image dimensions and mode match metadata expectations
            meta_width = metadata.get("width")
            meta_height = metadata.get("height")
            meta_mode = metadata.get("image_mode")

            if image.width != meta_width or image.height != meta_height:
                raise ValueError(
                    f"Image dimensions ({image.width}x{image.height}) do not match "
                    f"metadata dimensions ({meta_width}x{meta_height})."
                )
            if image.mode != meta_mode:
                raise ValueError(
                    f"Image mode '{image.mode}' does not match metadata mode '{meta_mode}'."
                )
            
            logger.info("CLI decrypt: Encrypted image validated successfully against metadata.")

        if not algorithm:
            raise ValueError(
                "Decryption algorithm must be specified via --algorithm or inferred from --metadata."
            )

        # Decrypt the image
        decrypted_image = decrypt_image(image, algorithm, args.key)

        # Determine output path
        if args.output:
            output_path = Path(args.output)
            # Force output to end with PNG
            if output_path.suffix.lower() != ".png":
                output_path = output_path.with_suffix(".png")
        else:
            # If metadata exists, try using original filename stem
            orig_name = None
            if args.metadata:
                orig_filename = metadata.get("original_filename")
                if orig_filename:
                    orig_name = Path(orig_filename).stem
            
            if not orig_name:
                orig_name = input_path.stem.replace("_encrypted", "")
            
            output_name = f"{orig_name}_decrypted.png"
            output_path = DECRYPTED_DIR / output_name

        output_path.parent.mkdir(parents=True, exist_ok=True)

        # Save as PNG (lossless)
        logger.info(f"CLI decrypt: Saving decrypted image to {output_path}")
        decrypted_image.save(output_path, format="PNG")

        # Format algorithm name for output
        algo_name_map = {
            "pixel_swap": "Pixel Swap",
            "mathematical": "Mathematical Pixel Transformation",
            "permutation": "Keyed Pixel Permutation",
            "hybrid": "Hybrid Pixel Mode"
        }
        friendly_algo = algo_name_map.get(algorithm, algorithm)

        print("\n========================================")
        print("PIXELCRYPT DECRYPTION COMPLETE")
        print("========================================")
        print(f"Algorithm:   {friendly_algo}")
        print(f"Input:       {input_path.resolve()}")
        print(f"Output:      {output_path.resolve()}")
        print(f"Resolution:  {decrypted_image.width}x{decrypted_image.height} ({decrypted_image.mode})")
        print("========================================\n")
        
        sys.exit(0)

    except Exception as e:
        logger.error(f"CLI decrypt failed: {e}", exc_info=True)
        print(f"\n[ERROR] PIXELCRYPT Decryption Failed: {e}\n", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
