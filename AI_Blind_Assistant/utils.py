import logging
import os
from dotenv import load_dotenv

# Load environment variables from .env file if it exists
load_dotenv()

def setup_logger(name="AIBulindAssistant"):
    """Set up a basic logger."""
    logger = logging.getLogger(name)
    if not logger.handlers:
        logger.setLevel(logging.INFO)
        formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(module)s - %(message)s')
        
        ch = logging.StreamHandler()
        ch.setFormatter(formatter)
        logger.addHandler(ch)
    return logger

logger = setup_logger()
