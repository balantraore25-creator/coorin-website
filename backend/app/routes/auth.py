from fastapi import (
    APIRouter,
    Cookie,
    Depends,
    HTTPException,
    Response,
    status,
)

from app.core.config import settings
from app.core.rate_limit import rate_limit
from app.core.security import (
    COOKIE_SETTINGS,
    REFRESH_COOKIE_PATH,
    get_current_user_payload,
    verify_access_token,
)
from app.schemas.auth import (
    AuthResponseSchema,
    ChangePasswordResponseSchema,
    ChangePasswordSchema,
    LoginResponseSchema,
    LoginSchema,
    LogoutResponseSchema,
    MeResponseSchema,
    RefreshResponseSchema,
    RegisterSchema,
    SessionResponseSchema,
)
from app.services.auth_service import (
    change_password,
    get_current_user_info,
    login_user,
    logout_user,
    refresh_user,
    register_user,
)

router = APIRouter(prefix="/auth", tags=["Authentication"])

_login_limit = [
    Depends(
        rate_limit("login", settings.LOGIN_RATE_LIMIT, settings.LOGIN_RATE_WINDOW_SECONDS)
    )
]
_register_limit = [Depends(rate_limit("register", 10, 3600))]


def _set_auth_cookies(
    response: Response,
    access_token: str,
    refresh_token: str | None,
) -> None:
    response.set_cookie(
        key="access_token",
        value=access_token,
        max_age=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        **COOKIE_SETTINGS,
    )
    # refresh_token vaut None quand une autre requête vient de faire la rotation :
    # on garde alors le cookie déjà envoyé au navigateur.
    if refresh_token:
        response.set_cookie(
            key="refresh_token",
            value=refresh_token,
            max_age=settings.REFRESH_TOKEN_EXPIRE_DAYS * 86400,
            **{**COOKIE_SETTINGS, "path": REFRESH_COOKIE_PATH},
        )


def _clear_auth_cookies(response: Response) -> None:
    # Mêmes path et domain que set_cookie, sinon le navigateur garde le cookie
    domain = COOKIE_SETTINGS.get("domain")
    response.delete_cookie(
        "access_token",
        path=COOKIE_SETTINGS.get("path", "/"),
        domain=domain,
    )
    response.delete_cookie("refresh_token", path=REFRESH_COOKIE_PATH, domain=domain)


# =====================================================
# REGISTER
# =====================================================

@router.post(
    "/register",
    response_model=AuthResponseSchema,
    status_code=status.HTTP_201_CREATED,
    dependencies=_register_limit,
)
async def register(data: RegisterSchema):
    return await register_user(data)


# =====================================================
# LOGIN
# =====================================================

@router.post(
    "/login",
    response_model=LoginResponseSchema,
    status_code=status.HTTP_200_OK,
    dependencies=_login_limit,
)
async def login(data: LoginSchema, response: Response):
    result = await login_user(data)
    tokens = result["tokens"]
    _set_auth_cookies(response, tokens["access_token"], tokens["refresh_token"])
    return result


# =====================================================
# REFRESH TOKEN
# =====================================================

@router.post(
    "/refresh",
    response_model=RefreshResponseSchema,
    status_code=status.HTTP_200_OK,
)
async def refresh(
    response: Response,
    refresh_token: str | None = Cookie(default=None),
):
    if not refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Refresh token missing",
        )

    result = await refresh_user(refresh_token)
    _set_auth_cookies(response, result["access_token"], result["refresh_token"])
    return result


# =====================================================
# LOGOUT
# =====================================================

@router.post(
    "/logout",
    response_model=LogoutResponseSchema,
    status_code=status.HTTP_200_OK,
)
async def logout(
    response: Response,
    refresh_token: str | None = Cookie(default=None),
    access_token: str | None = Cookie(default=None),
):
    result = await logout_user(refresh_token, access_token)
    _clear_auth_cookies(response)
    return result


# =====================================================
# CURRENT USER
# =====================================================

@router.get(
    "/me",
    response_model=MeResponseSchema,
    status_code=status.HTTP_200_OK,
)
async def me(payload: dict = Depends(get_current_user_payload)):
    user = await get_current_user_info(payload["sub"])
    return {"success": True, "user": user}


# =====================================================
# SESSION (appelée par le frontend au chargement)
# =====================================================

@router.get(
    "/session",
    response_model=SessionResponseSchema,
    status_code=status.HTTP_200_OK,
)
async def session(
    access_token: str | None = Cookie(default=None),
    refresh_token: str | None = Cookie(default=None),
):
    """
    - access token valide : 200 avec l'utilisateur ;
    - access token absent ou expiré mais refresh token présent : 401, le frontend
      lance alors le refresh puis rejoue la requête ;
    - aucun cookie (visiteur anonyme) : 200 avec user=null, sans erreur dans la console.
    """
    if access_token:
        payload = await verify_access_token(access_token)  # 401 si expiré
        user = await get_current_user_info(payload["sub"])
        return {"success": True, "user": user}

    if refresh_token:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Access token missing",
        )

    return {"success": True, "user": None}


# =====================================================
# CHANGE PASSWORD
# =====================================================

@router.put(
    "/change-password",
    response_model=ChangePasswordResponseSchema,
    status_code=status.HTTP_200_OK,
)
async def update_password(
    data: ChangePasswordSchema,
    payload: dict = Depends(get_current_user_payload),
):
    return await change_password(
        payload["sub"],
        data,
        current_session_id=payload.get("sid"),
    )
