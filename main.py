import logging
import time
import random
import sys
from tqdm import tqdm
from src.scraper.problem_scraper import LeetCodeScraper
from src.db.database import DatabaseManager

# Structured logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [%(levelname)s] %(name)s: %(message)s',
    handlers=[
        logging.FileHandler("logs/scraper.log"),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("Pipeline")


def run_pipeline():
    scraper = LeetCodeScraper()
    db = DatabaseManager()

    skip = 0
    limit = 50

    try:
        # Get total count for the progress bar
        total, _ = scraper.fetch_batch_slugs(0, 1)
        logger.info(f"Syncing {total} problems to PostgreSQL...")
    except Exception as e:
        logger.critical(f"Connection to LeetCode failed: {e}")
        return

    # PERFORMANCE TIP: Fetch existing slugs once to skip unnecessary detail calls
    with db.Session() as session:
        from src.db.models import Problem
        existing_slugs = {s[0] for s in session.query(Problem.title_slug).all()}

    logger.info(f"Skipping {len(existing_slugs)} already existing problems.")
    pbar = tqdm(total=total, desc="ETL Progress")
    pbar.update(len(existing_slugs))

    while skip < total:
        try:
            _, slugs = scraper.fetch_batch_slugs(skip, limit)
            batch_data = []  # Store raw dicts for high-speed bulk upsert

            for slug in slugs:
                if slug in existing_slugs:
                    continue

                try:
                    # fetch_detail returns a raw dict for high-speed bulk upsert
                    detail = scraper.fetch_detail(slug)

                    # Type casting as you requested
                    detail['frontend_id'] = str(detail['frontend_id']) if detail.get('frontend_id') else None
                    detail['internal_id'] = int(detail['internal_id']) if detail.get('internal_id') else None

                    batch_data.append(detail)

                    # Jittered delay to mimic human behavior and prevent IP bans
                    time.sleep(random.uniform(0.7, 1.2))
                    pbar.update(1)

                except Exception as e:
                    logger.error(f"Scrape failed for {slug}: {e}")

            # Send the raw dict list for PostgreSQL ON CONFLICT bulk upsert
            if batch_data:
                db.upsert_problems(batch_data)

            skip += limit

        except KeyboardInterrupt:
            logger.warning("Pipeline paused by user. Exiting safely.")
            break
        except Exception as e:
            logger.critical(f"Pipeline crashed at offset {skip}: {e}")
            break

    pbar.close()
    logger.info("Pipeline execution finished.")


if __name__ == "__main__":
    run_pipeline()