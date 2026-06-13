import os
import logging

# Load log level from env var or default to INFO
log_level_str = os.getenv("LOG_LEVEL", "INFO").upper()
log_level = getattr(logging, log_level_str, logging.INFO)

# Create/get logger
logger = logging.getLogger("recruitflow")
logger.setLevel(log_level)

# Prevent duplicate handlers if imported multiple times
if not logger.handlers:
    # Create console handler
    ch = logging.StreamHandler()
    ch.setLevel(log_level)
    
    # Create formatter
    formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    ch.setFormatter(formatter)
    
    # Add handler to logger
    logger.addHandler(ch)
