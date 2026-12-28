from datetime import datetime

from models.appointment import Appointment

MAX_TITLE = 100
MAX_LOCATION = 150
MAX_NOTES = 500


class AppointmentValidationError(Exception):
    """Los datos de la cita no cumplen las reglas."""


class AppointmentValidator:
    """Reglas de una cita antes de guardarla."""

    @staticmethod
    def validate(appt: Appointment) -> None:
        AppointmentValidator._validate_title(appt)
        AppointmentValidator._validate_date(appt)
        AppointmentValidator._validate_time(appt)
        AppointmentValidator._validate_location(appt)
        AppointmentValidator._validate_notes(appt)

    @staticmethod
    def _validate_title(appt: Appointment) -> None:
        if not appt.title or not appt.title.strip():
            raise AppointmentValidationError("El título de la cita no puede estar vacío.")
        if len(appt.title) > MAX_TITLE:
            raise AppointmentValidationError(
                f"El título es demasiado largo (máximo {MAX_TITLE} caracteres)."
            )

    @staticmethod
    def _validate_date(appt: Appointment) -> None:
        try:
            datetime.strptime(appt.date or "", "%Y-%m-%d")
        except ValueError:
            raise AppointmentValidationError(
                "Escribe una fecha real con el formato AAAA-MM-DD, por ejemplo 2027-01-15."
            ) from None

    @staticmethod
    def _validate_time(appt: Appointment) -> None:
        try:
            datetime.strptime(appt.time or "", "%H:%M")
        except ValueError:
            raise AppointmentValidationError(
                "Escribe una hora real con el formato HH:MM, por ejemplo 09:30."
            ) from None

    @staticmethod
    def _validate_location(appt: Appointment) -> None:
        if appt.location and len(appt.location) > MAX_LOCATION:
            raise AppointmentValidationError(
                f"El lugar es demasiado largo (máximo {MAX_LOCATION} caracteres)."
            )

    @staticmethod
    def _validate_notes(appt: Appointment) -> None:
        if appt.notes and len(appt.notes) > MAX_NOTES:
            raise AppointmentValidationError(
                f"Las notas son demasiado largas (máximo {MAX_NOTES} caracteres)."
            )
