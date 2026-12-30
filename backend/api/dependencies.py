"""Dependencias de FastAPI: crean los repositorios y servicios por petición."""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from data.appointment_repository import AppointmentRepository
from data.database import get_session
from data.intake_log_repository import IntakeLogRepository
from data.medication_repository import MedicationRepository
from data.reminder_repository import ReminderRepository
from data.schedule_repository import ScheduleRepository
from data.user_profile_repository import UserProfileRepository
from data.user_repository import UserRepository
from services.auth_service import AuthService
from services.reminders import ReminderService
from services.schedule_engine import ScheduleEngine
from services.security import read_token

SessionDep = Annotated[Session, Depends(get_session)]

# auto_error=False para responder con nuestro propio mensaje.
bearer_scheme = HTTPBearer(auto_error=False)


def get_auth_service(session: SessionDep) -> AuthService:
    return AuthService(UserRepository(session))


def get_current_user(
    session: SessionDep,
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer_scheme)],
):
    """Usuario de la sesión, o 401 si el token no sirve."""

    user_id = read_token(credentials.credentials) if credentials else None
    user = UserRepository(session).get_by_id(user_id) if user_id else None

    if user is None or UserRepository(session).get_by_id(user_id) is None:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Sesión no válida o vencida. Inicia sesión de nuevo.",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return user


AuthServiceDep = Annotated[AuthService, Depends(get_auth_service)]
CurrentUserDep = Annotated[str, Depends(get_current_user)]


# Cada repo solo ve los datos del usuario de la sesión.
def get_schedule_repo(session: SessionDep, user: CurrentUserDep) -> ScheduleRepository:
    return ScheduleRepository(session, user.id)


def get_medication_repo(session: SessionDep, user: CurrentUserDep) -> MedicationRepository:
    return MedicationRepository(session, ScheduleRepository(session, user.id), user.id)


def get_appointment_repo(session: SessionDep, user: CurrentUserDep) -> AppointmentRepository:
    return AppointmentRepository(session, user.id, user.role)


def get_reminder_repo(session: SessionDep, user: CurrentUserDep) -> ReminderRepository:
    return ReminderRepository(session, user.id)


def get_intake_log_repo(session: SessionDep, user: CurrentUserDep) -> IntakeLogRepository:
    return IntakeLogRepository(session, user.id)


def get_user_profile_repo(session: SessionDep, user: CurrentUserDep) -> UserProfileRepository:
    return UserProfileRepository(session, user.id)


def get_reminder_service(session: SessionDep, user: CurrentUserDep) -> ReminderService:
    schedules = ScheduleRepository(session, user.id)
    medications = MedicationRepository(session, schedules, user.id)
    return ReminderService(
        medication_repo=medications,
        schedule_repo=schedules,
        intake_repo=IntakeLogRepository(session, user.id),
        reminder_repo=ReminderRepository(session, user.id),
        schedule_engine=ScheduleEngine(medication_repo=medications, schedule_repo=schedules),
    )


ScheduleRepoDep = Annotated[ScheduleRepository, Depends(get_schedule_repo)]
MedicationRepoDep = Annotated[MedicationRepository, Depends(get_medication_repo)]
AppointmentRepoDep = Annotated[AppointmentRepository, Depends(get_appointment_repo)]
ReminderRepoDep = Annotated[ReminderRepository, Depends(get_reminder_repo)]
IntakeLogRepoDep = Annotated[IntakeLogRepository, Depends(get_intake_log_repo)]
UserProfileRepoDep = Annotated[UserProfileRepository, Depends(get_user_profile_repo)]
ReminderServiceDep = Annotated[ReminderService, Depends(get_reminder_service)]
