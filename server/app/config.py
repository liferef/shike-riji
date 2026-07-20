from functools import lru_cache

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    app_name: str = "Habit Record"
    debug: bool = True
    # sqlite for local; postgresql for docker/prod
    database_url: str = "sqlite+aiosqlite:///./habit.db"
    jwt_secret: str = "change-me-in-production"
    jwt_algorithm: str = "HS256"
    jwt_expire_days: int = 30

    wechat_app_id: str = ""
    wechat_app_secret: str = ""
    # Allow local/dev login without WeChat when true
    allow_dev_login: bool = True

    subscribe_template_id: str = ""
    reminder_hour: int = 20
    reminder_minute: int = 0
    timezone: str = "Asia/Shanghai"

    cors_origins: str = "*"


@lru_cache
def get_settings() -> Settings:
    return Settings()
