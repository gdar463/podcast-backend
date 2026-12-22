from typing import Literal

from pydantic import EmailStr, Field, PostgresDsn, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Configuration(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_ignore_empty=True, extra="ignore"
    )
    API_BASE: str = "/api"
    SECRET_KEY: str
    TOKEN_EXPIRE_MINUTES: int = 60 * 4  # 60 minutes * 4 hours
    ENV: Literal["development"] | None = None

    PROJECT_NAME: str
    DATABASE_URL: PostgresDsn

    @field_validator("DATABASE_URL", mode="before")
    @classmethod
    def _use_psycopg_driver(cls, value: str | PostgresDsn) -> str:
        database_url = str(value)
        for scheme in ("postgres://", "postgresql://"):
            if database_url.startswith(scheme):
                return database_url.replace(scheme, "postgresql+psycopg://", 1)
        return database_url

    INIT_ADMIN_EMAIL: EmailStr
    INIT_ADMIN_INVITE_CODE: str = Field(pattern=r"^[0-9a-z]{8}$")

    @field_validator("INIT_ADMIN_INVITE_CODE", mode="before")
    @classmethod
    def validate_invite_code(cls, code: str) -> str:
        return code.lower()

    S3_BUCKET: str
    S3_ENDPOINT_URL: str
    S3_ACCESS_KEY_ID: str
    S3_SECRET_ACCESS_KEY: str
    S3_REGION_NAME: str = "auto"

    GOOGLE_AUTH_URL: str
    GOOGLE_TOKEN_URL: str
    GOOGLE_STATE_KEY: str
    GCLOUD_CLIENT_ID: str
    GCLOUD_CLIENT_SECRET: str
    GCLOUD_CLIENT_REDIRECT: str
    GCLOUD_AUTH_SCOPE: str
    GCLOUD_AUTH_HD: str


config = Configuration()
