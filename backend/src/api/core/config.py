from pydantic import Field, PostgresDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env.local",
    )

    db_url: PostgresDsn = Field()
    debug: bool = Field(default=False)

    @field_validator("db_url", mode="after")
    @classmethod
    def format_db_url(cls, value: PostgresDsn) -> PostgresDsn:
        url = str(value).replace("postgresql://", "postgresql+asyncpg://", 1)
        return PostgresDsn(url)
