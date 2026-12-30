from __future__ import annotations

from typing import Protocol

from sqlalchemy import delete, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

# Import Data.
from data.errors import DatabaseError, NotFoundError
from data.ownership import owned_medication_ids, require_owned_medication
from data.tables import IntakeLogRow

# Import Models.
from models.intake_log import IntakeLog

# Import Validators.
from validators.intake_log_validator import IntakeLogValidator


class IntakeLogRepositoryProtocol(Protocol):
    """Outlines what a Intake log repository must implement."""

    def add(self, log: IntakeLog) -> IntakeLog: ...
    def update(self, log: IntakeLog) -> IntakeLog: ...
    def delete(self, log_id: str) -> None: ...
    def get_by_id(self, log_id: str) -> IntakeLog: ...
    def get_all(self) -> list[IntakeLog]: ...
    def get_by_medication(self, medication_id: str) -> list[IntakeLog]: ...


class IntakeLogRepository(IntakeLogRepositoryProtocol):
    """PostgreSQL-backed repository for Intake Log objects."""

    def __init__(self, session: Session, user_id: str) -> None:
        self.session = session
        self.user_id = user_id

    def add(self, log: IntakeLog) -> IntakeLog:
        """Stores this Intake log in the database and gives back the saved version."""

        IntakeLogValidator.validate(log)
        require_owned_medication(self.session, self.user_id, log.medication_id)

        try:
            self.session.add(
                IntakeLogRow(
                    id=log.id,
                    medication_id=log.medication_id,
                    scheduled_time=log.scheduled_time,
                    taken_time=log.taken_time,
                    amount_taken=log.amount_taken,
                    notes=log.notes,
                    created_at=log.created_at,
                )
            )
            self.session.commit()
        except SQLAlchemyError as e:
            self.session.rollback()
            raise DatabaseError(f"Failed to insert intake log: {e}") from e

        return log

    def update(self, log: IntakeLog) -> IntakeLog:
        """Overwrite the stored intake log with the new state."""

        IntakeLogValidator.validate(log)
        require_owned_medication(self.session, self.user_id, log.medication_id)

        row = self._get_row(log.id)

        row.medication_id = log.medication_id
        row.scheduled_time = log.scheduled_time
        row.taken_time = log.taken_time
        row.amount_taken = log.amount_taken
        row.notes = log.notes
        self.session.commit()
        return log

    def delete(self, log_id: str) -> None:
        """Delete the Intake log by the given ID."""

        self.session.execute(
            delete(IntakeLogRow).where(
                IntakeLogRow.id == log_id,
                IntakeLogRow.medication_id.in_(owned_medication_ids(self.user_id)),
            )
        )
        self.session.commit()

    def get_by_id(self, log_id: str) -> IntakeLog:
        """Look up a single Intake log by its unique ID."""

        return self._to_model(self._get_row(log_id))

    def get_all(self) -> list[IntakeLog]:
        """Return every Intake log stored in the repository."""

        rows = self.session.scalars(self._owned().order_by(IntakeLogRow.taken_time)).all()
        return [self._to_model(r) for r in rows]

    def get_by_medication(self, medication_id: str) -> list[IntakeLog]:
        """Fetch every Intake log recorded for the given medication."""

        rows = self.session.scalars(
            self._owned().where(IntakeLogRow.medication_id == medication_id)
        ).all()
        return [self._to_model(r) for r in rows]

    def _owned(self):
        return select(IntakeLogRow).where(
            IntakeLogRow.medication_id.in_(owned_medication_ids(self.user_id))
        )

    def _get_row(self, log_id: str) -> IntakeLogRow:
        row = self.session.scalars(self._owned().where(IntakeLogRow.id == log_id)).first()
        if row is None:
            raise NotFoundError(f"Intake log with id {log_id} not found.")
        return row

    @staticmethod
    def _to_model(row: IntakeLogRow) -> IntakeLog:
        return IntakeLog(
            id=row.id,
            medication_id=row.medication_id,
            scheduled_time=row.scheduled_time,
            taken_time=row.taken_time,
            amount_taken=row.amount_taken,
            notes=row.notes,
            created_at=row.created_at,
        )
