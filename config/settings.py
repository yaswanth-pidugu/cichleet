import os
from dotenv import load_dotenv

load_dotenv()


class Settings:
    DB_HOST = os.getenv("POSTGRES_HOST")
    DB_PORT = os.getenv("POSTGRES_PORT")
    DB_NAME = os.getenv("POSTGRES_DB")
    DB_USER = os.getenv("POSTGRES_USER")
    DB_PASSWORD = os.getenv("POSTGRES_PASSWORD")

    REQUIRED_VARS = ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]

    def validate(self):
        """Raise ValueError if any required env vars are missing."""
        missing = [v for v in self.REQUIRED_VARS if getattr(self, v) is None]
        if missing:
            raise ValueError(
                f"Missing required environment variables: "
                f"{', '.join('POSTGRES_' + v.replace('DB_', '') for v in missing)}. "
                f"Check your .env file."
            )


settings = Settings()