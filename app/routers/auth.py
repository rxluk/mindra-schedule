from fastapi import APIRouter, Depends, HTTPException, status

from app.core.config import RATE_LIMIT_LOGIN, RATE_LIMIT_REGISTER, RATE_LIMIT_WINDOW_SECONDS
from app.dependencies import AuthServiceDep, rate_limit
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse


router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post(
    "/register",
    response_model=UserResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(rate_limit(RATE_LIMIT_REGISTER, RATE_LIMIT_WINDOW_SECONDS))],
)
def register(data: RegisterRequest, auth_service: AuthServiceDep):
    try:
        return auth_service.register(data)
    except ValueError as error:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(error))


@router.post(
    "/login",
    response_model=TokenResponse,
    dependencies=[Depends(rate_limit(RATE_LIMIT_LOGIN, RATE_LIMIT_WINDOW_SECONDS))],
)
def login(data: LoginRequest, auth_service: AuthServiceDep):
    token = auth_service.login(data)

    if token is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid username or password.")

    return TokenResponse(access_token=token)
