"""Registro, ingreso y recuperación de contraseña. Son las únicas rutas que no piden token."""

from fastapi import APIRouter, status

from api.dependencies import AuthServiceDep, CurrentUserDep, SessionDep
from api.schemas import (
    LoginIn,
    RegisterIn,
    ResetPasswordIn,
    SecurityQuestionOut,
    TokenOut,
    UserOut,
)
from data.errors import NotFoundError
from data.tables import UserRow
from data.user_repository import UserRepository
from services.security import create_token

router = APIRouter(prefix="/auth", tags=["Autenticación"])


def _token_for(user: UserRow) -> TokenOut:
    return TokenOut(access_token=create_token(user.id), username=user.username)


@router.post("/register", response_model=TokenOut, status_code=status.HTTP_201_CREATED)
def register(body: RegisterIn, service: AuthServiceDep):
    user = service.register(
        body.username, body.password, body.security_question, body.security_answer
    )
    return _token_for(user)


@router.post("/login", response_model=TokenOut)
def login(body: LoginIn, service: AuthServiceDep):
    return _token_for(service.login(body.username, body.password))


@router.get("/security-question", response_model=SecurityQuestionOut)
def security_question(username: str, service: AuthServiceDep):
    question = service.get_security_question(username)
    if question is None:
        raise NotFoundError("No hay una cuenta con ese usuario.")
    return SecurityQuestionOut(security_question=question)


@router.post("/reset-password", status_code=status.HTTP_204_NO_CONTENT)
def reset_password(body: ResetPasswordIn, service: AuthServiceDep):
    service.reset_password(body.username, body.security_answer, body.new_password)


@router.get("/me", response_model=UserOut)
def me(user: CurrentUserDep, session: SessionDep):
    return UserRepository(session).get_by_id(user.id)