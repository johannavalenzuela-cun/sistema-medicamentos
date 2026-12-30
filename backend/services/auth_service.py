"""Registro, ingreso y recuperación de contraseña con pregunta de seguridad."""

import re
import uuid
from datetime import UTC, datetime, timedelta

from config import settings
from data.tables import UserRow
from data.user_repository import UsernameTakenError, UserRepository
from services.security import hash_secret, verify_secret

USERNAME_PATTERN = re.compile(r"^[a-z0-9._-]{3,30}$")
MIN_PASSWORD_LENGTH = 8
MIN_ANSWER_LENGTH = 2
MAX_QUESTION_LENGTH = 200


class AuthError(Exception):
    """Usuario, contraseña o respuesta mal (401)."""


class AuthValidationError(Exception):
    """Los datos no cumplen las reglas (422)."""


class AccountLockedError(Exception):
    """Cuenta bloqueada por muchos intentos fallidos (423)."""


def normalize_username(username: str) -> str:
    return username.strip().lower()


def normalize_answer(answer: str) -> str:
    """Sin mayúsculas ni espacios de más."""

    return " ".join(answer.lower().split())


class AuthService:
    def __init__(self, users: UserRepository):
        self.users = users

    def register(self, username: str, password: str, question: str, answer: str) -> UserRow:
        username = normalize_username(username)
        question = question.strip()
        answer = normalize_answer(answer)

        if not USERNAME_PATTERN.match(username):
            raise AuthValidationError(
                "El usuario debe tener entre 3 y 30 caracteres: letras, números, punto, guion o guion bajo."
            )
        self._validate_password(password)
        if not question or len(question) > MAX_QUESTION_LENGTH:
            raise AuthValidationError("Elige una pregunta de seguridad.")
        if len(answer) < MIN_ANSWER_LENGTH:
            raise AuthValidationError("Escribe la respuesta a la pregunta de seguridad.")

        if self.users.get_by_username(username) is not None:
            raise UsernameTakenError(username)

        return self.users.add(
            UserRow(
                id=str(uuid.uuid4()),
                username=username,
                password_hash=hash_secret(password),
                security_question=question,
                security_answer_hash=hash_secret(answer),
                failed_attempts=0,
                created_at=datetime.now(UTC),
            )
        )

    def login(self, username: str, password: str) -> UserRow:
        user = self.users.get_by_username(normalize_username(username))
        # Mismo mensaje exista o no el usuario, para no dar pistas.
        if user is None:
            raise AuthError("Usuario o contraseña incorrectos.")

        self._ensure_not_locked(user)
        if not verify_secret(user.password_hash, password):
            self._register_failure(user)
            raise AuthError("Usuario o contraseña incorrectos.")

        self._clear_failures(user)
        return user

    def get_security_question(self, username: str) -> str | None:
        user = self.users.get_by_username(normalize_username(username))
        return user.security_question if user else None

    def reset_password(self, username: str, answer: str, new_password: str) -> None:
        self._validate_password(new_password)

        user = self.users.get_by_username(normalize_username(username))
        if user is None:
            raise AuthError("La respuesta no es correcta.")

        self._ensure_not_locked(user)
        if not verify_secret(user.security_answer_hash, normalize_answer(answer)):
            self._register_failure(user)
            raise AuthError("La respuesta no es correcta.")

        user.password_hash = hash_secret(new_password)
        self._clear_failures(user)

    @staticmethod
    def _validate_password(password: str) -> None:
        if len(password) < MIN_PASSWORD_LENGTH:
            raise AuthValidationError(
                f"La contraseña debe tener al menos {MIN_PASSWORD_LENGTH} caracteres."
            )

    @staticmethod
    def _ensure_not_locked(user: UserRow) -> None:
        if user.locked_until and user.locked_until > datetime.now(UTC):
            raise AccountLockedError(
                f"Cuenta bloqueada por varios intentos fallidos. Intenta de nuevo en {settings.lock_minutes} minutos."
            )

    def _register_failure(self, user: UserRow) -> None:
        user.failed_attempts += 1
        if user.failed_attempts >= settings.max_failed_attempts:
            user.locked_until = datetime.now(UTC) + timedelta(minutes=settings.lock_minutes)
            user.failed_attempts = 0
        self.users.save()

    def _clear_failures(self, user: UserRow) -> None:
        user.failed_attempts = 0
        user.locked_until = None
        self.users.save()
