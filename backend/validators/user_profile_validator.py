from datetime import date, datetime
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from models.user_profile import UserProfile

MAX_NAME = 100
MAX_CONTACT = 100
MAX_NOTES = 500
OLDEST_BIRTH_YEAR = 1900


class UserProfileValidationError(Exception):
    """Los datos del perfil no cumplen las reglas."""


class UserProfileValidator:
    """Reglas del perfil antes de guardarlo. Casi todos los campos son opcionales."""

    @staticmethod
    def validate(profile: UserProfile) -> None:
        UserProfileValidator._validate_name(profile)
        UserProfileValidator._validate_birth_date(profile)
        UserProfileValidator._validate_timezone(profile)
        UserProfileValidator._validate_contact(profile)
        UserProfileValidator._validate_notes(profile)

    @staticmethod
    def _validate_name(profile: UserProfile) -> None:
        if profile.name and len(profile.name) > MAX_NAME:
            raise UserProfileValidationError(
                f"El nombre es demasiado largo (máximo {MAX_NAME} caracteres)."
            )

    @staticmethod
    def _validate_birth_date(profile: UserProfile) -> None:
        if not profile.date_of_birth:
            return
        try:
            birth = datetime.strptime(profile.date_of_birth, "%Y-%m-%d").date()
        except ValueError:
            raise UserProfileValidationError(
                "Escribe la fecha de nacimiento con el formato AAAA-MM-DD, por ejemplo 1990-05-20."
            ) from None
        if birth > date.today():
            raise UserProfileValidationError("La fecha de nacimiento no puede estar en el futuro.")
        if birth.year < OLDEST_BIRTH_YEAR:
            raise UserProfileValidationError("Revisa el año de la fecha de nacimiento.")

    @staticmethod
    def _validate_timezone(profile: UserProfile) -> None:
        try:
            ZoneInfo(profile.timezone or "")
        except (ZoneInfoNotFoundError, ValueError):
            raise UserProfileValidationError(
                "Escribe una zona horaria válida, por ejemplo America/Bogota o UTC."
            ) from None

    @staticmethod
    def _validate_contact(profile: UserProfile) -> None:
        if profile.emergency_contact and len(profile.emergency_contact) > MAX_CONTACT:
            raise UserProfileValidationError(
                f"El contacto de emergencia es demasiado largo (máximo {MAX_CONTACT} caracteres)."
            )

    @staticmethod
    def _validate_notes(profile: UserProfile) -> None:
        if profile.notes and len(profile.notes) > MAX_NOTES:
            raise UserProfileValidationError(
                f"Las notas de salud son demasiado largas (máximo {MAX_NOTES} caracteres)."
            )
