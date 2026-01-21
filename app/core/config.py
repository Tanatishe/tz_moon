from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_name: str = "Organizations API"
    api_key: str = Field(default="secret-api-key-123", validation_alias="API_KEY")
    database_url: str = "postgresql+asyncpg://postgres:postgres@localhost:5432/organizations_db"


settings = Settings()
