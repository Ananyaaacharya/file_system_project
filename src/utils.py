"""
Utility functions for the file system
"""
import logging
import os
from datetime import datetime

def setup_logging(log_file="data/filesystem.log", level="INFO"):
    """
    Configure logging for the file system.
    
    Args:
        log_file (str): Path to log file
        level (str): Logging level (DEBUG, INFO, WARNING, ERROR)
    """
    # Create data directory if it doesn't exist
    os.makedirs(os.path.dirname(log_file), exist_ok=True)
    
    # Configure logging
    logging.basicConfig(
        level=getattr(logging, level),
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(log_file),
            logging.StreamHandler()  # Also print to console
        ]
    )
    
    logger = logging.getLogger("FileSystem")
    logger.info("Logging system initialized")
    return logger

def get_timestamp():
    """Get current timestamp in standard format."""
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")
