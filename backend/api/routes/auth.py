from fastapi import APIRouter, Request

from backend.api.deps import DB, CurrentUser
from backend.core.tokens import create_token
from backend.schemas.auth import (AdvocateRegisterIn, ClientRegisterIn, LoginIn, ProfileUpdateIn,
                                  TokenOut, UserOut)
from backend.schemas.common import Detail
from backend.services import auth_service

router = APIRouter(prefix="/auth", tags=["Accounts"])


@router.post("/register/client", response_model=Detail, status_code=201)
def register_client(data: ClientRegisterIn, db: DB):
    auth_service.register_client(db, data)
    return Detail(detail="Account created.")


@router.post("/register/advocate", response_model=Detail, status_code=201)
def register_advocate(data: AdvocateRegisterIn, db: DB):
    auth_service.register_advocate(db, data)
    return Detail(detail="Account created. An administrator must verify your profile.")


@router.post("/login", response_model=TokenOut)
def login(data: LoginIn, request: Request, db: DB):
    ip = request.client.host if request.client else "unknown"
    user = auth_service.authenticate(db, data.email, data.password, ip)
    return TokenOut(access_token=create_token(user.id), user=auth_service.to_user_out(user))


@router.get("/me", response_model=UserOut)
def me(user: CurrentUser):
    return auth_service.to_user_out(user)


@router.patch("/me", response_model=UserOut)
def update_me(data: ProfileUpdateIn, user: CurrentUser, db: DB):
    return auth_service.to_user_out(auth_service.update_name(db, user, data.name))
