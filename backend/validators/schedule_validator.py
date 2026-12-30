from datetime import date, time

# Import Models.
from models.schedule import Schedule


# A dedicated exception type for schedule validation errors.
# Using a specific custom exception
# Allows the UI, repo and engine to specifically catch schedule related
# validation issues and handle them efficiently.
class ScheduleValidationError(Exception):
    """Custom exception for schedule validation errors."""

class ScheduleValidator:
    """Validates Schedule objects before saving or processing."""

    @staticmethod
    def validate(schedule: Schedule):
        """Ensure the schedule is struturally sound before use."""

       # Validate that the schedule has at least one valid time
        # All time entries are proper datetime.time objects.
        ScheduleValidator._validate_times(schedule)
        # Ensure start_date and end_date are valid and in logical order.
        ScheduleValidator._validate_dates(schedule)
        # Confirms that the frequency field must have values which are allowed. (Daily, weekly, etc)
        ScheduleValidator._validate_frequency(schedule)
        # If schedule is weekly, this ensures days_of_week is valid and non empty.
        ScheduleValidator._validate_days_of_week(schedule)

    @staticmethod
    def _validate_times(schedule: Schedule):
        """Check that the schedules time values are valid."""

        # Schedule must have at least one time.
        if not schedule.times:
            raise ScheduleValidationError("El horario debe incluir al menos una hora del día.")
        
        # Ensures every entry in the list is a proper datetime.time object.
        # Protects against user bugs or incorrect deserialisation.
        for t in schedule.times:
            if not isinstance(t, time):
                raise ScheduleValidationError(f"Hora no válida: {t}")
            
        # Convert the list to a set to detect duplicate entries.
        # If the set is smaller, it means at least one time was duplicated.
        if len(schedule.times) > len(set(schedule.times)):
            raise ScheduleValidationError("No se permiten horas repetidas.")
        
    @staticmethod
    def _validate_dates(schedule: Schedule):
        """Ensure dates are present, well formed and logically consistent."""

        if not isinstance(schedule.start_date, date):
            raise ScheduleValidationError("La fecha de inicio no es válida.")

        if schedule.end_date is not None:
            if not isinstance(schedule.end_date, date):
                raise ScheduleValidationError("La fecha de fin no es válida.")

            if schedule.start_date > schedule.end_date:
                raise ScheduleValidationError("La fecha de inicio no puede ser posterior a la fecha de fin.")

    @staticmethod
    def _validate_frequency(schedule: Schedule):
        """Ensure the frequency is present, valid and supported by the system."""

        allowed = {"daily", "weekly", "custom"}

        if schedule.frequency not in allowed:
            raise ScheduleValidationError(
                f"Frecuencia no válida: '{schedule.frequency}'. "
                f"Valores permitidos: {', '.join(sorted(allowed))}"
            )

    @staticmethod
    def _validate_days_of_week(schedule: Schedule):
        """Check that the schedules chose week days are valid."""

        if schedule.frequency != "weekly":
            return

        if not schedule.days_of_week:
            raise ScheduleValidationError("Los horarios semanales deben indicar los días de la semana.")

        for d in schedule.days_of_week:
            if d not in range(7):
                raise ScheduleValidationError(
                    f"Día de la semana no válido: '{d}'. Debe estar entre 0 (lunes) y 6 (domingo)."
                )

