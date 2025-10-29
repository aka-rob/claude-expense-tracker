"""Image handling for receipt pictures."""

import os
import shutil
from pathlib import Path
from typing import Optional
from PIL import Image


class ImageHandler:
    """Manages receipt image storage and processing."""

    def __init__(self, receipts_dir: str = "receipts"):
        """Initialize image handler with receipts directory."""
        self.receipts_dir = Path(receipts_dir)
        self.receipts_dir.mkdir(exist_ok=True)

    def save_receipt(self, source_path: str, expense_id: str) -> Optional[str]:
        """
        Save a receipt image and return the storage path.

        Args:
            source_path: Path to the source image file
            expense_id: Unique ID of the associated expense

        Returns:
            Relative path to the saved receipt or None if failed
        """
        try:
            source = Path(source_path)
            if not source.exists():
                print(f"Error: Source file not found: {source_path}")
                return None

            # Preserve original extension
            extension = source.suffix.lower()
            if extension not in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
                print(f"Error: Unsupported image format: {extension}")
                return None

            # Create filename from expense ID
            filename = f"{expense_id}{extension}"
            dest_path = self.receipts_dir / filename

            # Copy the file
            shutil.copy2(source, dest_path)

            # Optionally compress/resize large images
            self._optimize_image(dest_path)

            # Return relative path
            return str(dest_path)

        except Exception as e:
            print(f"Error saving receipt: {e}")
            return None

    def _optimize_image(self, image_path: Path, max_size: int = 1920):
        """Optimize image size to reduce storage space."""
        try:
            with Image.open(image_path) as img:
                # Only resize if image is larger than max_size
                if max(img.size) > max_size:
                    ratio = max_size / max(img.size)
                    new_size = tuple(int(dim * ratio) for dim in img.size)
                    img = img.resize(new_size, Image.Resampling.LANCZOS)
                    img.save(image_path, optimize=True, quality=85)
        except Exception as e:
            # If optimization fails, keep original
            print(f"Warning: Could not optimize image: {e}")

    def get_receipt_path(self, expense_id: str) -> Optional[Path]:
        """Get the path to a receipt image."""
        # Check for common extensions
        for ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp']:
            path = self.receipts_dir / f"{expense_id}{ext}"
            if path.exists():
                return path
        return None

    def delete_receipt(self, expense_id: str) -> bool:
        """Delete a receipt image."""
        receipt_path = self.get_receipt_path(expense_id)
        if receipt_path and receipt_path.exists():
            try:
                receipt_path.unlink()
                return True
            except Exception as e:
                print(f"Error deleting receipt: {e}")
        return False

    def receipt_exists(self, expense_id: str) -> bool:
        """Check if a receipt exists for an expense."""
        return self.get_receipt_path(expense_id) is not None
