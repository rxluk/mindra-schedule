from fastapi import APIRouter, HTTPException, status

from app.dependencies import AuthServiceDep
from app.schemas.auth import LoginRequest, RegisterRequest, TokenResponse, UserResponse


router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
def register(data: RegisterRequest, auth_service: AuthServiceDep):
    try:
        return auth_service.register(data)
    except ValueError as error:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, str(error))


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest, auth_service: AuthServiceDep):
    token = auth_service.login(data)

    if token is None:
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "Invalid username or password.")

    return TokenResponse(access_token=token)
