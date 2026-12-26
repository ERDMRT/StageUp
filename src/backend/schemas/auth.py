from datetime import datetime
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

# Üst sınır: çok uzun şifreyi hash'lemek sunucuyu yorar. Alt sınır: tahmin edilmesi kolay kısa şifreler.
Password = Annotated[str, Field(min_length=8, max_length=128)]
# PostgreSQL metin sütunları NUL karakterini kabul etmez; veritabanına ulaşırsa 500 olurdu.
NO_NUL = r"^[^\x00]*$"


class RegisterRequest(BaseModel):
    # Şifre doğrulama hatalarında girdinin kendisi hata mesajına (ve loglara) yazılmaz.
    model_config = ConfigDict(hide_input_in_errors=True)

    email: EmailStr
    password: Password
    full_name: Annotated[str | None, Field(max_length=120, pattern=NO_NUL)] = None

    @field_validator("full_name")
    @classmethod
    def blank_to_none(cls, value: str | None) -> str | None:
        return (value or "").strip() or None


class LoginRequest(BaseModel):
    model_config = ConfigDict(hide_input_in_errors=True)

    # Biçim burada denetlenmez: hatalı biçimli e-posta da "e-posta ya da şifre hatalı" yanıtını alır.
    email: Annotated[str, Field(min_length=1, max_length=320, pattern=NO_NUL)]
    password: Annotated[str, Field(min_length=1, max_length=128)]


class UserResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    full_name: str | None
    created_at: datetime


class TokenResponse(BaseModel):
    access_token: str
    token_type: Literal["bearer"] = "bearer"
    expires_in: int = Field(description="Token'ın geçerlilik süresi, saniye")
