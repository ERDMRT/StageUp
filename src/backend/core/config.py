import re
from functools import lru_cache
from typing import Annotated, Literal

from pydantic import Field, SecretStr, field_validator
from pydantic_settings import BaseSettings, NoDecode, SettingsConfigDict

LogLevel = Literal["DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"]


class Settings(BaseSettings):
    """Uygulama ayarları. Değerler ortam değişkenlerinden, yerelde `.env` dosyasından okunur.

    Zorunlu bir değişken eksikse uygulama açılışta hata verir; yanlış ayarla çalışmaya başlamaz.
    """

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    database_url: str = Field(min_length=1)
    # HS256 en az 32 baytlık anahtar ister (RFC 7518); kısa anahtar kaba kuvvetle bulunabilir.
    jwt_secret: SecretStr = Field(min_length=32)
    # Yenileme token'ı yok; süre dolunca kullanıcı tekrar giriş yapar.
    jwt_expire_minutes: int = Field(default=60 * 24, gt=0)
    gemini_api_key: SecretStr | None = None
    llm_model: str | None = None
    # İlan araması için; tanımlı değilse özellik kapalı kalır.
    jooble_api_key: SecretStr | None = None
    log_level: LogLevel = "INFO"
    # Virgülle ayrılmış adresler. Canlıda arayüz ve API aynı adresten sunulduğu için boş kalabilir.
    cors_origins: Annotated[list[str], NoDecode] = []
    # Kullanıcı başına ilan analizi sınırı; LLM'in ücretsiz kotasını tek kullanıcı tüketemesin.
    analysis_rate_limit: int = Field(default=20, gt=0)
    analysis_rate_window_seconds: int = Field(default=60 * 60, gt=0)
    # Kullanıcı başına ilan arama sınırı; Jooble'ın günlük 100 isteklik ücretsiz kotası ortak kullanılır.
    job_search_rate_limit: int = Field(default=10, gt=0)
    job_search_rate_window_seconds: int = Field(default=60 * 60, gt=0)
    # E-posta başına art arda hatalı giriş sınırı; şifre deneme yanılmayla bulunamasın.
    login_rate_limit: int = Field(default=10, gt=0)
    login_rate_window_seconds: int = Field(default=15 * 60, gt=0)

    @field_validator("log_level", mode="before")
    @classmethod
    def uppercase_log_level(cls, value: object) -> object:
        return value.upper() if isinstance(value, str) else value

    @field_validator("cors_origins", mode="before")
    @classmethod
    def split_cors_origins(cls, value: object) -> object:
        return [part for part in value.split(",") if part.strip()] if isinstance(value, str) else value

    @field_validator("cors_origins")
    @classmethod
    def validate_cors_origins(cls, value: list[str]) -> list[str]:
        """Tarayıcı `Origin` başlığını yolsuz gönderir; `https://ornek.com/yol` hiçbir zaman eşleşmezdi."""
        origins = [origin.strip().rstrip("/") for origin in value]
        for origin in origins:
            if not re.fullmatch(r"https?://[^/*\s]+", origin):
                raise ValueError(f"CORS_ORIGINS'te tam adres beklenir (ör. https://ornek.com): {origin!r}")
        return origins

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
