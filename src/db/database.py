import logging
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, scoped_session
from sqlalchemy.dialects.postgresql import insert
from config.settings import settings
from src.db.models import Base, Problem
from urllib.parse import quote_plus

logger = logging.getLogger("LeetCodeScraper.Database")


class DatabaseManager:
    def __init__(self):
        settings.validate()
        safe_password = quote_plus(settings.DB_PASSWORD)
        self.db_url = (
            f"postgresql://{settings.DB_USER}:{safe_password}@"
            f"{settings.DB_HOST}:{settings.DB_PORT}/{settings.DB_NAME}"
        )

        self.engine = create_engine(
            self.db_url,
            pool_pre_ping=True,
            echo=False
        )

        self.session_factory = sessionmaker(bind=self.engine)
        self.Session = scoped_session(self.session_factory)
        self._init_db()

    def _init_db(self):
        try:
            Base.metadata.create_all(self.engine)
            logger.info("Database tables initialized successfully.")
        except Exception as e:
            logger.error(f"Error initializing database tables: {e}")
            raise

    def upsert_problems(self, problem_dicts):
        """
        High-performance bulk upsert using PostgreSQL's ON CONFLICT.
        Expects a list of dictionaries, not objects.
        """
        if not problem_dicts:
            return

        session = self.Session()
        try:
            # PostgreSQL specific 'INSERT ... ON CONFLICT'
            stmt = insert(Problem).values(problem_dicts)

            # Define what to update if the title_slug already exists
            update_dict = {
                c.name: stmt.excluded[c.name]
                for c in Problem.__table__.columns
                if not c.primary_key and c.name != 'title_slug'
            }

            upsert_stmt = stmt.on_conflict_do_update(
                index_elements=['title_slug'],
                set_=update_dict
            )

            session.execute(upsert_stmt)
            session.commit()
            logger.info(f"Bulk synced {len(problem_dicts)} problems to DB.")
        except Exception as e:
            session.rollback()
            logger.error(f"Bulk sync failed: {e}")
            raise
        finally:
            self.Session.remove()
