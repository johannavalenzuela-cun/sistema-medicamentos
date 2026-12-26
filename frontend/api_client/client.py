"""Cliente HTTP del backend.

Cada clase *Api expone los mismos métodos que tenían los repositorios SQLite
originales (add, get_all, get_by_id, update, delete...), así las pantallas
siguen funcionando igual pero los datos viven en el backend (PostgreSQL).
"""

import os
from collections.abc import Callable
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
import httpx

from api_client import serializers as s
from models.appointment import Appointment
from models.intake_log import IntakeLog
from models.medication import Medication
from models.reminder import Reminder
from models.reminder_event import ReminderEvent
from models.schedule import Schedule
from models.user_profile import UserProfile

current_dir = Path(__file__).resolve().parent

env_path = next(
    (parent / ".env" for parent in [current_dir, *current_dir.parents]
     if (parent / ".env").is_file()),
    None
)

if env_path:
    load_dotenv(env_path, override=True)
    print(f".env encontrado: {env_path}")
else:
    print("ERROR: No se encontró el archivo .env")

DEFAULT_API_URL = os.getenv("HEALTH_API_URL", "http://127.0.0.1:8000")


class ApiError(Exception):
    """Error devuelto por la API o problema de conexión."""


class NotFoundError(ApiError):
    """El recurso pedido no existe (HTTP 404)."""


class ApiValidationError(ApiError):
    """La API rechazó los datos enviados (HTTP 422)."""


class UnauthorizedError(ApiError):
    """Credenciales malas o sesión vencida (HTTP 401)."""


def _detail(response: httpx.Response, default: str) -> str:
    try:
        return str(response.json().get("detail", default))
    except (ValueError, AttributeError):
        return default


class _Http:
    """Envoltura de httpx que traduce los códigos HTTP a excepciones."""

    def __init__(self, base_url: str, timeout: float = 10.0):
        self.client = httpx.Client(base_url=base_url, timeout=timeout)
        # Solo en memoria: al cerrar la app toca volver a entrar.
        self.token: str | None = None
        # Avisa cuando la sesión venció.
        self.on_session_expired: Callable[[], None] | None = None

    def request(self, method: str, path: str, **kwargs) -> Any:
        if self.token:
            kwargs["headers"] = {
                **kwargs.get("headers", {}),
                "Authorization": f"Bearer {self.token}",
            }

        try:
            response = self.client.request(method, path, **kwargs)
        except httpx.HTTPError as e:
            raise ApiError(f"No se pudo conectar con la API: {e}") from e

        if response.status_code == 401:
            had_session = self.token is not None
            self.token = None
            if had_session and self.on_session_expired:
                self.on_session_expired()
            raise UnauthorizedError(_detail(response, "Debes iniciar sesión."))
        if response.status_code == 404:
            raise NotFoundError(_detail(response, "No encontrado"))
        if response.status_code == 422:
            raise ApiValidationError(_detail(response, "Datos no válidos"))
        if response.is_error:
            raise ApiError(_detail(response, f"Error {response.status_code}: {response.text}"))
        return response.json() if response.content else None


class AuthApi:
    def __init__(self, http: _Http):
        self.http = http
        self.username: str | None = None

    @property
    def is_logged_in(self) -> bool:
        return self.http.token is not None

    def _start_session(self, data: dict) -> None:
        self.http.token = data["access_token"]
        self.username = data["username"]

    def register(self, username: str, password: str, question: str, answer: str) -> None:
        data = self.http.request(
            "POST",
            "/auth/register",
            json={
                "username": username,
                "password": password,
                "security_question": question,
                "security_answer": answer,
            },
        )
        self._start_session(data)

    def login(self, username: str, password: str) -> None:
        data = self.http.request(
            "POST", "/auth/login", json={"username": username, "password": password}
        )
        self._start_session(data)

    def logout(self) -> None:
        self.http.token = None
        self.username = None

    def get_security_question(self, username: str) -> str:
        data = self.http.request("GET", "/auth/security-question", params={"username": username})
        return data["security_question"]

    def reset_password(self, username: str, answer: str, new_password: str) -> None:
        self.http.request(
            "POST",
            "/auth/reset-password",
            json={"username": username, "security_answer": answer, "new_password": new_password},
        )


class MedicationApi:
    def __init__(self, http: _Http):
        self.http = http

    def add(self, medication: Medication) -> Medication:
        data = self.http.request("POST", "/medications", json=s.medication_to_json(medication))
        return s.medication_from_json(data)

    def get_all(self) -> list[Medication]:
        return [s.medication_from_json(m) for m in self.http.request("GET", "/medications")]

    def get_by_id(self, medication_id: str) -> Medication:
        return s.medication_from_json(self.http.request("GET", f"/medications/{medication_id}"))

    def update(self, medication: Medication) -> Medication:
        data = self.http.request(
            "PUT", f"/medications/{medication.id}", json=s.medication_to_json(medication)
        )
        return s.medication_from_json(data)

    def delete(self, medication_id: str) -> None:
        self.http.request("DELETE", f"/medications/{medication_id}")


class ScheduleApi:
    def __init__(self, http: _Http):
        self.http = http

    def add(self, schedule: Schedule) -> Schedule:
        data = self.http.request("POST", "/schedules", json=s.schedule_to_json(schedule))
        return s.schedule_from_json(data)

    def get_all(self) -> list[Schedule]:
        return [s.schedule_from_json(x) for x in self.http.request("GET", "/schedules")]

    def get_by_id(self, schedule_id: str) -> Schedule:
        return s.schedule_from_json(self.http.request("GET", f"/schedules/{schedule_id}"))

    def get_by_medication(self, medication_id: str) -> list[Schedule]:
        data = self.http.request("GET", f"/medications/{medication_id}/schedules")
        return [s.schedule_from_json(x) for x in data]

    def update(self, schedule: Schedule) -> Schedule:
        data = self.http.request(
            "PUT", f"/schedules/{schedule.id}", json=s.schedule_to_json(schedule)
        )
        return s.schedule_from_json(data)

    def delete(self, schedule_id: str) -> None:
        self.http.request("DELETE", f"/schedules/{schedule_id}")

    def delete_by_medication(self, medication_id: str) -> None:
        self.http.request("DELETE", f"/medications/{medication_id}/schedules")


class AppointmentApi:
    def __init__(self, http: _Http):
        self.http = http

    def add(self, appointment: Appointment) -> Appointment:
        data = self.http.request("POST", "/appointments", json=s.appointment_to_json(appointment))
        return s.appointment_from_json(data)

    def get_all(self) -> list[Appointment]:
        return [s.appointment_from_json(a) for a in self.http.request("GET", "/appointments")]

    def get_by_id(self, appointment_id: str) -> Appointment | None:
        try:
            data = self.http.request("GET", f"/appointments/{appointment_id}")
        except NotFoundError:
            return None
        return s.appointment_from_json(data)

    def update(self, appointment: Appointment) -> Appointment:
        data = self.http.request(
            "PUT", f"/appointments/{appointment.id}", json=s.appointment_to_json(appointment)
        )
        return s.appointment_from_json(data)

    def delete(self, appointment_id: str) -> None:
        self.http.request("DELETE", f"/appointments/{appointment_id}")


class ReminderApi:
    def __init__(self, http: _Http):
        self.http = http

    def add(self, reminder: Reminder) -> Reminder:
        data = self.http.request("POST", "/reminders", json=s.reminder_to_json(reminder))
        return s.reminder_from_json(data)

    def get_all(self) -> list[Reminder]:
        return [s.reminder_from_json(r) for r in self.http.request("GET", "/reminders")]

    def get_by_id(self, reminder_id: str) -> Reminder:
        return s.reminder_from_json(self.http.request("GET", f"/reminders/{reminder_id}"))

    def get_by_schedule(self, schedule_id: str) -> list[Reminder]:
        data = self.http.request("GET", "/reminders", params={"schedule_id": schedule_id})
        return [s.reminder_from_json(r) for r in data]

    def update(self, reminder: Reminder) -> Reminder:
        data = self.http.request(
            "PUT", f"/reminders/{reminder.id}", json=s.reminder_to_json(reminder)
        )
        return s.reminder_from_json(data)

    def delete(self, reminder_id: str) -> None:
        self.http.request("DELETE", f"/reminders/{reminder_id}")

    def get_due(self) -> list[ReminderEvent]:
        """Recordatorios que deben mostrarse ahora (los calcula el backend)."""
        return [s.reminder_event_from_json(e) for e in self.http.request("GET", "/reminders/due")]


class IntakeLogApi:
    def __init__(self, http: _Http):
        self.http = http

    def add(self, log: IntakeLog) -> IntakeLog:
        data = self.http.request("POST", "/intake-logs", json=s.intake_log_to_json(log))
        return s.intake_log_from_json(data)

    def get_all(self) -> list[IntakeLog]:
        return [s.intake_log_from_json(x) for x in self.http.request("GET", "/intake-logs")]

    def get_by_id(self, log_id: str) -> IntakeLog:
        return s.intake_log_from_json(self.http.request("GET", f"/intake-logs/{log_id}"))

    def get_by_medication(self, medication_id: str) -> list[IntakeLog]:
        data = self.http.request("GET", "/intake-logs", params={"medication_id": medication_id})
        return [s.intake_log_from_json(x) for x in data]

    def update(self, log: IntakeLog) -> IntakeLog:
        data = self.http.request("PUT", f"/intake-logs/{log.id}", json=s.intake_log_to_json(log))
        return s.intake_log_from_json(data)

    def delete(self, log_id: str) -> None:
        self.http.request("DELETE", f"/intake-logs/{log_id}")


class UserProfileApi:
    def __init__(self, http: _Http):
        self.http = http

    def get_profile(self) -> UserProfile | None:
        try:
            return s.user_profile_from_json(self.http.request("GET", "/profile"))
        except NotFoundError:
            return None

    def save_profile(self, profile: UserProfile) -> UserProfile:
        data = self.http.request("PUT", "/profile", json=s.user_profile_to_json(profile))
        return s.user_profile_from_json(data)


class ApiClient:
    """Reemplaza a la antigua clase Database: mismos atributos, datos remotos."""

    def __init__(self, base_url: str = DEFAULT_API_URL):
        self.base_url = base_url
        self.http = _Http(base_url)
        self.auth = AuthApi(self.http)
        self.medications = MedicationApi(self.http)
        self.schedules = ScheduleApi(self.http)
        self.appointments = AppointmentApi(self.http)
        self.reminders = ReminderApi(self.http)
        self.intake_logs = IntakeLogApi(self.http)
        self.user_profile = UserProfileApi(self.http)

    def is_online(self) -> bool:
        """True si la API responde en /health."""
        try:
            return self.http.request("GET", "/health") == {"status": "ok"}
        except ApiError:
            return False
