from datetime import UTC, datetime

# Import Models.
from models.intake_log import IntakeLog


# A dedicated exception type for intake log validation failures.
# This allows the UI or repository to catch log-specific issues
# and handle them cleanly.
class IntakeLogValidationError(Exception):
    """Custom exception for intake log validation errors."""


class IntakeLogValidator:
    """Validates IntakeLog objects before saving or updating."""

    @staticmethod
    def validate(log: IntakeLog):
        """Ensure the intake log is complete and all checks pass."""

        # Ensure that the log references a valid medication ID.
        IntakeLogValidator._validate_medication_id(log)
        # Validate the scheduled time.
        IntakeLogValidator._validate_scheduled_time(log)
        # Confirm the taken_time is a valid datetime and not in the future.
        IntakeLogValidator._validate_taken_time(log)
        # Validate the amount taken of medication must be numeric.
        IntakeLogValidator._validate_amount_taken(log)
        # Validate optional notes, ensuring that they are a string.
        IntakeLogValidator._validate_notes(log)
        # Validate when the entry was created.
        IntakeLogValidator._validate_created_at(log)

    @staticmethod
    def _validate_medication_id(log: IntakeLog):
        """
        Confirm medication ID is present, 
        non-empty and structured correctly.
        """

        # medication_id must be a non-empty string.
        if not log.medication_id or not isinstance(log.medication_id, str):
            raise IntakeLogValidationError("Debe indicar un medicamento válido.")

    @staticmethod
    def _validate_scheduled_time(log: IntakeLog):
        """
        Confirm scheduled time is present, well formed and chronologically
        sound.
        """

        # scheduled_time may be None (manual logs are allowed).
        if log.scheduled_time is None:
            return

        # If provided, it must be a datetime object.
        if not isinstance(log.scheduled_time, datetime):
            raise IntakeLogValidationError("La hora programada no es válida.")

        # Optional: prevent future scheduled times.
        if log.scheduled_time > datetime.now(UTC):
            raise IntakeLogValidationError("La hora programada no puede estar en el futuro.")

    @staticmethod
    def _validate_taken_time(log: IntakeLog):
        """Ensure the intake log has a valid taken_time."""

        # taken_time must always be a datetime.
        if not isinstance(log.taken_time, datetime):
            raise IntakeLogValidationError("La hora de la toma no es válida.")

        # taken_time cannot be in the future.
        if log.taken_time > datetime.now(UTC):
            raise IntakeLogValidationError("La hora de la toma no puede estar en el futuro.")

        # Optional: ensure taken_time is not before scheduled_time.
        if log.scheduled_time and log.taken_time < log.scheduled_time:
            raise IntakeLogValidationError(
                "La hora de la toma no puede ser anterior a la hora programada."
            )

    @staticmethod
    def _validate_amount_taken(log: IntakeLog):
        """Confirm amount taken is present, numeric and within limits."""

        # amount_taken must be a number.
        if not isinstance(log.amount_taken, (int, float)):
            raise IntakeLogValidationError("La cantidad tomada debe ser un número.")

        # amount_taken must be non-negative.
        if log.amount_taken <= 0:
            raise IntakeLogValidationError("La cantidad tomada debe ser mayor que 0.")

    @staticmethod
    def _validate_notes(log: IntakeLog):
        """Check that notes provided are acceptable and entered correctly."""

        # Notes are optional, but if provided, they must be a string.
        if log.notes is not None and not isinstance(log.notes, str):
            raise IntakeLogValidationError("Las notas deben ser texto.")

        # Optional: enforce a reasonable length limit.
        if log.notes and len(log.notes) > 500:
            raise IntakeLogValidationError("Las notas son demasiado largas (máximo 500 caracteres).")
        
    @staticmethod
    def _validate_created_at(log: IntakeLog):
        """Ensure Intake log has a valid creation timestamp."""
        
        # Created time must be a datetime.
        if not isinstance(log.created_at, datetime):
            raise IntakeLogValidationError("La fecha de creación no es válida.")
        
        # Created log cannot be past the date of entry (in the future.)
        if log.created_at > datetime.now(UTC):
            raise IntakeLogValidationError("La fecha de creación no puede estar en el futuro.")
        
    def add(self, log: IntakeLog):
        """Record this intake event in the log store."""
        
        # Ensure intake entry meets all validation rules.
        IntakeLogValidator.validate(log)

    def update(self, log: IntakeLog):
        """Provide changes to a previously saved intake record."""

        # Ensure intake entry meets all validation rules.
        IntakeLogValidator.validate(log)