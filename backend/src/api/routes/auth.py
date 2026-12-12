import uuid

from fastapi import APIRouter, status

from api.dto.auth import LoginRequest, LoginResponse, SignupRequest, SignupResponse

router = APIRouter()

@router.post("/register", status_code=status.HTTP_201_CREATED)
async def signup(request: SignupRequest) -> SignupResponse:
    return SignupResponse(access_token="",id=uuid.uuid4(),name="",email="kartikeyshahi@hotmail.com")

@router.post("/login")
async def login(request: LoginRequest) -> LoginResponse:
    return LoginResponse(access_token="")
