"""Project settings."""

from pydantic import BaseModel


class Settings(BaseModel):
    """Runtime settings for JobMatch Agent."""

    model_name: str = "gpt-4o-mini"
    database_url: str = "sqlite:///jobmatch.db"


settings = Settings()

