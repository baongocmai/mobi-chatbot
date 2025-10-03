# processor/utils.py

import logging
from pathlib import Path

def get_logger(name):
    logger = logging.getLogger(name)
    logger.setLevel(logging.INFO)

    if not logger.handlers:
        ch = logging.StreamHandler()
        ch.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s')
        ch.setFormatter(formatter)
        logger.addHandler(ch)

    return logger

def ensure_dir(directory):
    """Ensure directory exists, create if not"""
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=True)
    return directory