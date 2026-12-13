
from pydantic import Field, PostgresDsn
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env.local",
    )

    db_url: PostgresDsn = Field()
    db_pool_size: int = Field(default=5)
    debug: bool = Field(default=False)
    jwt_secret: str = Field(default="insecure-dev-secret")
    access_token_expire_minutes: int = Field(default=15)
    refresh_token_expire_days: int = Field(default=30)
    cors_origins: list[str] = Field(
        default=["http://localhost:5173"]
    )
