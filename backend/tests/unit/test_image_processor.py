"""Tests for image processor service"""
import pytest
import os
import tempfile
from datetime import datetime
from pathlib import Path
from PIL import Image

# Mock the config
class MockSettings:
    THUMBNAIL_SIZE = (200, 200)
    PREVIEW_SIZE = (800, 600)
    MAX_FILE_SIZE = 100 * 1024 * 1024
    SUPPORTED_FORMATS = {'JPEG', 'PNG', 'WEBP', 'GIF', 'BMP'}
    THUMBNAILS_DIR = tempfile.gettempdir()
    PREVIEWS_DIR = tempfile.gettempdir()

# Create a test image
def create_test_image(path, size=(1000, 800)):
    """Create a test JPEG image"""
    img = Image.new('RGB', size, color='red')
    img.save(path, 'JPEG')
    return path


@pytest.mark.unit
def test_image_validation():
    """Test image validation"""
    with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as f:
        image_path = create_test_image(f.name)
    
    try:
        from backend.src.services.image_processor import ImageProcessor
        is_valid, error, fmt = ImageProcessor.validate_image(image_path, 'test.jpg')
        assert is_valid == True
        assert fmt == 'JPEG'
    finally:
        os.unlink(image_path)


@pytest.mark.unit
def test_exif_date_extraction():
    """Test EXIF date extraction with fallback"""
    with tempfile.NamedTemporaryFile(suffix='.jpg', delete=False) as f:
        image_path = create_test_image(f.name)
    
    try:
        from backend.src.services.image_processor import ImageProcessor
        date = ImageProcessor.extract_exif_date(image_path)
        assert isinstance(date, datetime)
    finally:
        os.unlink(image_path)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
