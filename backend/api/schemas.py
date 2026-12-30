"""Esquemas Pydantic: definen el JSON que entra y sale de la API.

Los esquemas *In* son lo que envía el cliente; los *Out* lo que responde la API.
Los *Out* se construyen directamente desde los dataclasses del dominio
gracias a ``from_attributes=True``.
"""

from datetime import date, datetime, time

from pydantic import BaseModel, ConfigDict, Field


class OutModel(BaseModel):
    model_config = ConfigDict(from_attributes=True)


# --- Autenticación ---
# Las reglas las revisa AuthService, para dar los mensajes en español.
class RegisterIn(BaseModel):
    username: str
    password: str
    security_question: str
    security_answer: str


class LoginIn(BaseModel):
    username: str
    password: str


class ResetPasswordIn(BaseModel):
    username: str
    security_answer: str
    new_password: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    username: str


class SecurityQuestionOut(BaseModel):
    security_question: str


class UserOut(OutModel):
    id: str
    username: str
    role: str


# --- Horarios (schedules) ---
class ScheduleIn(BaseModel):
    medication_id: str
    times: list[time] = Field(min_length=1)
    days_of_week: list[int] = []
    frequency: str = "daily"
    start_date: date
    end_date: date | None = None
    is_active: bool = True


class ScheduleOut(OutModel):
    id: str
    medication_id: str
    times: list[time]
    days_of_week: list[int]
    frequency: str
    start_date: date
    end_date: date | None
    is_active: bool
    created_at: datetime


# --- Medicamentos ---
class MedicationIn(BaseModel):
    name: str
    description: str = ""
    dosage: str = ""
    notes: str = ""
    is_active: bool = True


class MedicationOut(OutModel):
    id: str
    name: str
    description: str
    dosage: str
    notes: str
    is_active: bool
    created_at: datetime
    updated_at: datetime
    schedule: list[ScheduleOut]


# --- Citas ---
class AppointmentIn(BaseModel):
    title: str
    date: str
    time: str
    location: str = ""
    notes: str | None = None


class AppointmentOut(OutModel):
    id: str
    title: str
    date: str
    time: str
    location: str
    notes: str | None


# --- Recordatorios ---
class ReminderIn(BaseModel):
    medication_id: str
    scheduled_id: str
    enabled: bool = True
    reminder_offset_minutes: int = 10


class ReminderOut(OutModel):
    id: str
    medication_id: str
    scheduled_id: str
    enabled: bool
    reminder_offset_minutes: int


class ReminderEventOut(OutModel):
    medication_id: str
    schedule_id: str
    schedule_time: datetime
    reminder_time: datetime
    is_taken: bool
    is_overdue: bool


# --- Registro de tomas ---
class IntakeLogIn(BaseModel):
    medication_id: str
    scheduled_time: datetime | None = None
    taken_time: datetime | None = None
    amount_taken: float = 0.0
    notes: str | None = None


class IntakeLogOut(OutModel):
    id: str
    medication_id: str
    scheduled_time: datetime | None
    taken_time: datetime
    amount_taken: float
    notes: str | None
    created_at: datetime


# --- Perfil de usuario ---
class UserProfileIn(BaseModel):
    name: str | None = None
    timezone: str = "UTC"
    preferred_units: dict[str, str] = {}
    date_of_birth: str | None = None
    emergency_contact: str | None = None
    notes: str | None = None


class UserProfileOut(OutModel):
    id: str
    name: str | None
    timezone: str
    preferred_units: dict[str, str]
    date_of_birth: str | None
    emergency_contact: str | None
    notes: str | None
    created_at: datetime
    updated_at: datetime
