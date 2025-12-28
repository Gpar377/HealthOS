"""Logging configuration for HealthOS."""
import logging
import sys
from datetime import datetime
import os

def setup_logging(level=logging.INFO):
    """Configure logging for HealthOS."""
    
    os.makedirs("logs", exist_ok=True)
    
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(f"logs/healthos_{datetime.now().strftime('%Y%m%d')}.log"),
            logging.StreamHandler(sys.stdout)
        ]
    )
    
    return logging.getLogger("HealthOS")

logger = setup_logging()
