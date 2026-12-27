from datetime import UTC, datetime

# Import Models.
from models.medication import Medication


# A dedicated exception type for medication validation failures.
# This allows the UI or repository to catch medication-specific
# issues and handle them cleanly.
class MedicationValidationError(Exception):
    """Custom exception for medication validation errors."""


class MedicationValidator:
    """Validates Medication objects before saving or updating."""

    @staticmethod
    def validate(med: Medication):
        """Ensure the medication is complete and checks all the required rules."""

        # Ensures the medication has a name.
        MedicationValidator._validate_name(med)
        # Confirm dosage information is present and valid.
        MedicationValidator._validate_dosage(med)
        MedicationValidator._validate_description(med)
        # Validate notes (optional) ensuring they are a string.
        MedicationValidator._validate_notes(med)
        # Verify the medication id is valid. usually auto generated.
        MedicationValidator._validate_id(med)
        # Ensures created_at is a proper datetime and not set in the future.
        MedicationValidator._validate_created_at(med)

    @staticmethod
    def _validate_name(med: Medication):
        """Ensure the medication has a valid name."""

        # Medication name must be present and meaningful.
        if not med.name or not med.name.strip():
            raise MedicationValidationError("El nombre del medicamento no puede estar vacío.")

        # Optional: enforce a reasonable length limit.
        if len(med.name) > 100:
            raise MedicationValidationError("El nombre del medicamento es demasiado largo (máximo 100 caracteres).")

    @staticmethod
    def _validate_dosage(med: Medication):
        """Ensure the dosage values is present and acceptable."""

        # Dosage must be provided (e.g., '10mg', '2 tablets').
        if not med.dosage or not med.dosage.strip():
            raise MedicationValidationError("La dosis no puede estar vacía.")

        # Optional: enforce a reasonable length limit.
        if len(med.dosage) > 50:
            raise MedicationValidationError("La dosis es demasiado larga (máximo 50 caracteres).")

    @staticmethod
    def _validate_description(med: Medication):
        if med.description and len(med.description) > 500:
            raise MedicationValidationError(
                "La descripción es demasiado larga (máximo 500 caracteres)."
            )

    @staticmethod
    def _validate_notes(med: Medication):
        """Check that the notes provided are acceptable and valid."""

        # Notes are optional, but if provided, they must be a string.
        if med.notes is not None and not isinstance(med.notes, str):
            raise MedicationValidationError("Las notas deben ser texto.")

        # Optional: enforce a reasonable length limit.
        if med.notes and len(med.notes) > 500:
            raise MedicationValidationError("Las notas son demasiado largas (máximo 500 caracteres).")

    @staticmethod
    def _validate_id(med: Medication):
        """Ensure that the medication has a valid and acceptable ID."""

        # ID should always be a non-empty string (usually auto-generated).
        if not med.id or not isinstance(med.id, str):
            raise MedicationValidationError("El identificador del medicamento no es válido.")

    @staticmethod
    def _validate_created_at(med: Medication):
        """Ensure the medication has a valid creation timestamp."""

        # created_at must be a datetime object.
        if not isinstance(med.created_at, datetime):
            raise MedicationValidationError("La fecha de creación no es válida.")

        # Optional: prevent future timestamps.
        if med.created_at > datetime.now(UTC):
            raise MedicationValidationError("La fecha de creación no puede estar en el futuro.")