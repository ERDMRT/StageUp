from fastapi import APIRouter, HTTPException, status

from src.backend.api.deps import CurrentUser, SessionDep, SettingsDep
from src.backend.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from src.backend.services import auth as auth_service

router = APIRouter(prefix="/auth", tags=["kimlik doğrulama"])

EMAIL_TAKEN_MESSAGE = "Bu e-posta adresiyle kayıtlı bir hesap var."
INVALID_CREDENTIALS_MESSAGE = "E-posta ya da şifre hatalı."


@router.post(
    "/register",
    status_code=status.HTTP_201_CREATED,
    responses={409: {"description": "E-posta zaten kayıtlı"}},
)
def register(body: RegisterRequest, session: SessionDep) -> UserResponse:
    try:
        user = auth_service.register(
            session, email=body.email, password=body.password, full_name=body.full_name
        )
    except auth_service.EmailAlreadyRegisteredError:
        raise HTTPException(status.HTTP_409_CONFLICT, EMAIL_TAKEN_MESSAGE) from None
    return UserResponse.model_validate(user)


@router.post("/login", responses={401: {"description": "E-posta ya da şifre hatalı"}})
def login(body: LoginRequest, session: SessionDep, settings: SettingsDep) -> TokenResponse:
    try:
        user = auth_service.authenticate(session, email=body.email, password=body.password)
    except auth_service.InvalidCredentialsError:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            INVALID_CREDENTIALS_MESSAGE,
            headers={"WWW-Authenticate": "Bearer"},
        ) from None
    token = auth_service.issue_access_token(user, settings)
    return TokenResponse(access_token=token.value, expires_in=token.expires_in_seconds)


@router.get("/me", responses={401: {"description": "Token yok ya da geçersiz"}})
def me(current_user: CurrentUser) -> UserResponse:
    return UserResponse.model_validate(current_user)
