from functools import lru_cache
from typing import Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


class Settings(BaseSettings):
    """Uygulama ayarları. Değerler ortam değişkenlerinden, yerelde `.env` dosyasından okunur.

    Zorunlu bir değişken eksikse uygulama açılışta hata verir; yanlış ayarla çalışmaya başlamaz.
    """

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = Field(min_length=1)
    jwt_secret: SecretStr = Field(min_length=1)
    # Yenileme token'ı yok; süre dolunca kullanıcı tekrar giriş yapar.
    jwt_expire_minutes: int = Field(default=60 * 24, gt=0)
    gemini_api_key: SecretStr | None = None
    llm_model: str | None = None
    log_level: LogLevel = "INFO"

    @field_validator("log_level", mode="before")
    @classmethod
    def uppercase_log_level(cls, value: object) -> object:
        return value.upper() if isinstance(value, str) else value

    @property
    def sqlalchemy_database_url(self) -> str:
        """Neon ve Render adresi `postgresql://` ile verir; SQLAlchemy'ye psycopg 3 sürücüsünü söyler."""
        for prefix in ("postgresql://", "postgres://"):
            if self.database_url.startswith(prefix):
                return "postgresql+psycopg://" + self.database_url[len(prefix) :]
        return self.database_url


@lru_cache
def get_settings() -> Settings:
    return Settings()
