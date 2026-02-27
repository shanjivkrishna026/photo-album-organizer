import logging
import uuid
from datetime import datetime
from contextlib import contextmanager

# Setup structured logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)


def get_logger(name: str) -> logging.Logger:
    """Get a logger instance"""
    return logging.getLogger(name)


@contextmanager
def log_operation(operation_name: str, logger: logging.Logger):
    """Context manager for logging operations with timing"""
    request_id = str(uuid.uuid4())[:8]
    start_time = datetime.utcnow()
    logger.info(f"[{request_id}] Starting: {operation_name}")
    
    try:
        yield request_id
        elapsed = (datetime.utcnow() - start_time).total_seconds()
        logger.info(f"[{request_id}] Completed: {operation_name} ({elapsed:.2f}s)")
    except Exception as e:
        elapsed = (datetime.utcnow() - start_time).total_seconds()
        logger.error(f"[{request_id}] Failed: {operation_name} ({elapsed:.2f}s) - {str(e)}")
        raise
