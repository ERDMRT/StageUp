from fastapi import APIRouter, HTTPException, Request, status

from src.backend.api.deps import CurrentUser, SessionDep, SettingsDep
from src.backend.repositories.users import normalize_email
from src.backend.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse
from src.backend.services import auth as auth_service

router = APIRouter(prefix="/auth", tags=["kimlik doğrulama"])

EMAIL_TAKEN_MESSAGE = "Bu e-posta adresiyle kayıtlı bir hesap var."
INVALID_CREDENTIALS_MESSAGE = "E-posta ya da şifre hatalı."
TOO_MANY_LOGINS_MESSAGE = "Çok fazla hatalı giriş denemesi. Lütfen bir süre sonra tekrar deneyin."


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


@router.post(
    "/login",
    responses={
        401: {"description": "E-posta ya da şifre hatalı"},
        429: {"description": "Bu e-posta için çok fazla hatalı deneme"},
    },
)
def login(body: LoginRequest, request: Request, session: SessionDep, settings: SettingsDep) -> TokenResponse:
    # Deneme şifreye bakılmadan önce sayılır, başarılı girişte sıfırlanır: aynı anda gönderilen denemeler
    # sınırı aşamaz. Kayıtlı olmayan e-posta da sayılır; 429, e-postanın kayıtlı olduğunu ele vermez.
    limiter = request.app.state.login_rate_limiter
    limiter_key = normalize_email(body.email)
    retry_after = limiter.hit(limiter_key)
    if retry_after is not None:
        raise HTTPException(
            status.HTTP_429_TOO_MANY_REQUESTS,
            TOO_MANY_LOGINS_MESSAGE,
            headers={"Retry-After": str(retry_after)},
        )
    try:
        user = auth_service.authenticate(session, email=body.email, password=body.password)
    except auth_service.InvalidCredentialsError:
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED,
            INVALID_CREDENTIALS_MESSAGE,
            headers={"WWW-Authenticate": "Bearer"},
        ) from None
    limiter.reset(limiter_key)
    token = auth_service.issue_access_token(user, settings)
    return TokenResponse(access_token=token.value, expires_in=token.expires_in_seconds)


@router.get("/me", responses={401: {"description": "Token yok ya da geçersiz"}})
def me(current_user: CurrentUser) -> UserResponse:
    return UserResponse.model_validate(current_user)
