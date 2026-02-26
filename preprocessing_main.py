import logging
import sys
import os

from src.preprocessing.pipeline import run_preprocessing

# Ensure logs directory exists
os.makedirs("logs", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.FileHandler("logs/preprocessing.log"),
        logging.StreamHandler(sys.stdout)
    ]
)

if __name__ == "__main__":
    logging.info("Starting preprocessing pipeline...")
    run_preprocessing()
    logging.info("Preprocessing finished successfully.")