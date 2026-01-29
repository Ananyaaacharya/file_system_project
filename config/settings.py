"""
File System Configuration Settings
"""

# Storage Configuration
BLOCK_SIZE = 4096           # 4KB per block
NUM_BLOCKS = 256            # 256 blocks = 1MB total
TOTAL_STORAGE = BLOCK_SIZE * NUM_BLOCKS  # 1MB

# File Constraints
MAX_FILENAME_LENGTH = 255   # Maximum characters in filename
MAX_FILE_SIZE = 512 * 1024  # 512KB maximum per file
MAX_FILES = 256             # Maximum number of files

# Performance Targets (in milliseconds)
TARGET_CREATE_TIME = 100
TARGET_READ_TIME = 500
TARGET_WRITE_TIME = 500
TARGET_LIST_TIME = 50

# File System Metadata
FS_VERSION = "1.0"
FS_NAME = "SimpleFS"

# Persistence
PERSISTENCE_FILE = "data/filesystem.dat"
AUTO_SAVE = True

# Logging
LOG_LEVEL = "INFO"
LOG_FILE = "data/filesystem.log"
