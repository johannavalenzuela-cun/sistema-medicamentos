from __future__ import annotations

from typing import Protocol

from sqlalchemy import delete, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

# Import Data.
from data.errors import DatabaseError, NotFoundError
from data.ownership import owned_medication_ids, require_owned_medication
from data.tables import ReminderRow

# Import Models
from models.reminder import Reminder

# Import Validators.
from validators.reminder_validator import ReminderValidator


class ReminderRepositoryProtocol(Protocol):
    """Outlines what a Reminder repository must implement."""

    def add(self, reminder: Reminder) -> Reminder: ...
    def update(self, reminder: Reminder) -> Reminder: ...
    def delete(self, reminder_id: str) -> None: ...
    def get_by_id(self, reminder_id: str) -> Reminder: ...
    def get_all(self) -> list[Reminder]: ...
    def get_by_schedule(self, schedule_id: str) -> list[Reminder]: ...
    def get_by_medication(self, medication_id: str) -> list[Reminder]: ...


class ReminderRepository(ReminderRepositoryProtocol):
    """PostgreSQL-backed repository for Reminder settings."""

    def __init__(self, session: Session, user_id: str):
        self.session = session
        self.user_id = user_id

    def add(self, reminder: Reminder) -> Reminder:
        """Save a new reminder and return the stored version."""

        ReminderValidator.validate(reminder)
        require_owned_medication(self.session, self.user_id, reminder.medication_id)

        try:
            self.session.add(
                ReminderRow(
                    id=reminder.id,
                    medication_id=reminder.medication_id,
                    schedule_id=reminder.scheduled_id,
                    enabled=reminder.enabled,
                    reminder_offset_minutes=reminder.reminder_offset_minutes,
                )
            )
            self.session.commit()
        except SQLAlchemyError as e:
            self.session.rollback()
            raise DatabaseError(f"Failed to insert reminder: {e}") from e

        return reminder

    def update(self, reminder: Reminder) -> Reminder:
        """Overwrite the stored Reminder with the new state."""

        ReminderValidator.validate(reminder)
        require_owned_medication(self.session, self.user_id, reminder.medication_id)

        row = self._get_row(reminder.id)

        row.medication_id = reminder.medication_id
        row.schedule_id = reminder.scheduled_id
        row.enabled = reminder.enabled
        row.reminder_offset_minutes = reminder.reminder_offset_minutes

        try:
            self.session.commit()
        except SQLAlchemyError as e:
            self.session.rollback()
            raise DatabaseError(f"Failed to update reminder: {e}") from e

        return reminder

    def delete(self, reminder_id: str) -> None:
        """Delete a reminder from the database."""

        self.session.execute(
            delete(ReminderRow).where(
                ReminderRow.id == reminder_id,
                ReminderRow.medication_id.in_(owned_medication_ids(self.user_id)),
            )
        )
        self.session.commit()

    def get_by_id(self, reminder_id: str) -> Reminder:
        """Fetch a reminder from the database."""

        return self._to_model(self._get_row(reminder_id))

    def get_all(self) -> list[Reminder]:
        """Return a list of all reminders."""

        return [self._to_model(r) for r in self.session.scalars(self._owned()).all()]

    def get_by_schedule(self, schedule_id: str) -> list[Reminder]:
        """Return a list of reminders by schedule."""

        rows = self.session.scalars(
            self._owned().where(ReminderRow.schedule_id == schedule_id)
        ).all()
        return [self._to_model(r) for r in rows]

    def get_by_medication(self, medication_id: str) -> list[Reminder]:
        """Return a list of reminders by medication."""

        rows = self.session.scalars(
            self._owned().where(ReminderRow.medication_id == medication_id)
        ).all()
        return [self._to_model(r) for r in rows]

    def _owned(self):
        return select(ReminderRow).where(
            ReminderRow.medication_id.in_(owned_medication_ids(self.user_id))
        )

    def _get_row(self, reminder_id: str) -> ReminderRow:
        row = self.session.scalars(self._owned().where(ReminderRow.id == reminder_id)).first()
        if row is None:
            raise NotFoundError(f"Reminder with id {reminder_id} not found")
        return row

    @staticmethod
    def _to_model(row: ReminderRow) -> Reminder:
        return Reminder(
            id=row.id,
            medication_id=row.medication_id,
            scheduled_id=row.schedule_id,
            enabled=row.enabled,
            reminder_offset_minutes=row.reminder_offset_minutes,
        )
