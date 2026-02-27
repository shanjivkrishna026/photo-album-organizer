"""Custom error classes for API"""


class PhotoAlbumException(Exception):
    """Base exception for photo album domain"""
    
    def __init__(self, code: str, message: str, status_code: int = 500, details: dict = None):
        self.code = code
        self.message = message
        self.status_code = status_code
        self.details = details or {}
        super().__init__(self.message)


class ResourceNotFound(PhotoAlbumException):
    """Resource not found"""
    
    def __init__(self, resource_type: str, resource_id: str):
        code = f"{resource_type.upper()}_NOT_FOUND"
        message = f"{resource_type} not found"
        details = {resource_type.lower() + "_id": resource_id}
        super().__init__(code, message, 404, details)


class AlbumNotFound(ResourceNotFound):
    """Album not found"""
    def __init__(self, album_id: str):
        super().__init__("Album", album_id)


class PhotoNotFound(ResourceNotFound):
    """Photo not found"""
    def __init__(self, photo_id: str):
        super().__init__("Photo", photo_id)


class DateGroupNotFound(ResourceNotFound):
    """DateGroup not found"""
    def __init__(self, date_group_id: str):
        super().__init__("DateGroup", date_group_id)


class InvalidOrder(PhotoAlbumException):
    """Invalid display order"""
    
    def __init__(self, message: str, new_display_order: int):
        super().__init__(
            "INVALID_ORDER",
            message,
            400,
            {"new_display_order": new_display_order}
        )


class InvalidFile(PhotoAlbumException):
    """Invalid file error"""
    
    def __init__(self, message: str, filename: str, error_code: str = "INVALID_FILE"):
        super().__init__(
            error_code,
            message,
            400,
            {"filename": filename}
        )


class FileTooLarge(InvalidFile):
    """File exceeds size limit"""
    
    def __init__(self, filename: str, file_size: int, max_size: int):
        message = f"File exceeds maximum size limit ({max_size // (1024*1024)}MB)"
        super().__init__(message, filename, "FILE_TOO_LARGE")


class TooManyFiles(PhotoAlbumException):
    """Too many files in request"""
    
    def __init__(self, file_count: int, max_files: int):
        super().__init__(
            "TOO_MANY_FILES",
            f"Maximum {max_files} files per import request",
            429,
            {"file_count": file_count, "max_files": max_files}
        )


class UnsupportedFormat(InvalidFile):
    """Unsupported image format"""
    
    def __init__(self, filename: str, format_str: str):
        message = f"Image format not supported: {format_str}"
        super().__init__(message, filename, "UNSUPPORTED_FORMAT")


class NoFiles(PhotoAlbumException):
    """No files provided"""
    
    def __init__(self):
        super().__init__(
            "NO_FILES",
            "No files provided in request",
            400
        )


class DatabaseError(PhotoAlbumException):
    """Database operation failed"""
    
    def __init__(self, message: str = "Database operation failed"):
        super().__init__(
            "DATABASE_ERROR",
            message,
            500
        )


class ImportError(PhotoAlbumException):
    """Import operation failed"""
    
    def __init__(self, message: str = "Unexpected error during import"):
        super().__init__(
            "IMPORT_ERROR",
            message,
            500
        )
