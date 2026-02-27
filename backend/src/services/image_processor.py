"""Image processing service for EXIF extraction and thumbnail generation"""
import os
import piexif
from datetime import datetime
from pathlib import Path
from PIL import Image
from config import settings
from utils.logger import get_logger

logger = get_logger(__name__)


class ImageProcessor:
    """Handle image processing, EXIF extraction, and thumbnail generation"""

    SUPPORTED_FORMATS = {'JPEG', 'PNG', 'WEBP', 'GIF', 'BMP'}

    @staticmethod
    def extract_exif_date(image_path: str) -> datetime:
        """
        Extract date from EXIF data with fallback chain:
        1. EXIF DateTime_Original (tag 36867)
        2. EXIF DateTime (tag 306)
        3. File modification time
        4. Current time
        """
        try:
            # Try reading EXIF data
            exif_dict = piexif.load(image_path)
            
            # Try DateTime_Original (36867)
            if "Exif" in exif_dict and 36867 in exif_dict["Exif"]:
                date_str = exif_dict["Exif"][36867].decode('utf-8')
                return datetime.strptime(date_str, "%Y:%m:%d %H:%M:%S")
            
            # Try DateTime (306)
            if "0th" in exif_dict and 306 in exif_dict["0th"]:
                date_str = exif_dict["0th"][306].decode('utf-8')
                return datetime.strptime(date_str, "%Y:%m:%d %H:%M:%S")
        except Exception as e:
            logger.warning(f"Failed to extract EXIF date from {image_path}: {str(e)}")
        
        # Fallback to file modification time
        try:
            mtime = os.path.getmtime(image_path)
            return datetime.fromtimestamp(mtime)
        except Exception:
            pass
        
        # Final fallback to current time
        logger.warning(f"Using current time for {image_path}")
        return datetime.utcnow()

    @staticmethod
    def generate_thumbnail(image_path: str, photo_id: str) -> str:
        """
        Generate thumbnail image and save to disk
        Returns: Path to thumbnail file
        """
        try:
            # Open image
            img = Image.open(image_path)
            
            # Resize to thumbnail size
            img.thumbnail(settings.THUMBNAIL_SIZE, Image.Resampling.LANCZOS)
            
            # Save thumbnail
            thumbnail_filename = f"{photo_id}.jpg"
            thumbnail_path = Path(settings.THUMBNAILS_DIR) / thumbnail_filename
            img.save(str(thumbnail_path), "JPEG", quality=85)
            
            logger.info(f"Generated thumbnail: {thumbnail_path}")
            return str(thumbnail_path)
        except Exception as e:
            logger.error(f"Failed to generate thumbnail for {image_path}: {str(e)}")
            raise

    @staticmethod
    def generate_preview(image_path: str, photo_id: str) -> str:
        """
        Generate preview image and save to disk
        Returns: Path to preview file
        """
        try:
            # Open image
            img = Image.open(image_path)
            
            # Resize to preview size
            img.thumbnail(settings.PREVIEW_SIZE, Image.Resampling.LANCZOS)
            
            # Save preview
            preview_filename = f"{photo_id}_preview.jpg"
            preview_path = Path(settings.PREVIEWS_DIR) / preview_filename
            img.save(str(preview_path), "JPEG", quality=90)
            
            logger.info(f"Generated preview: {preview_path}")
            return str(preview_path)
        except Exception as e:
            logger.error(f"Failed to generate preview for {image_path}: {str(e)}")
            raise

    @staticmethod
    def validate_image(file_path: str, filename: str) -> tuple:
        """
        Validate image format and size
        Returns: (is_valid, error_message, format_string)
        """
        try:
            # Check file size
            file_size = os.path.getsize(file_path)
            if file_size > settings.MAX_FILE_SIZE:
                return (False, f"File exceeds {settings.MAX_FILE_SIZE // (1024*1024)}MB limit", None)
            
            # Check format
            img = Image.open(file_path)
            img_format = img.format
            
            if img_format not in settings.SUPPORTED_FORMATS:
                return (False, f"Format not supported: {img_format}", img_format)
            
            return (True, None, img_format)
        except Exception as e:
            return (False, f"Invalid image file: {str(e)}", None)
