from __future__ import annotations

import uuid
from datetime import UTC, datetime
from typing import Protocol

from sqlalchemy import delete, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

# Import Data.
from data.errors import DatabaseError, NotFoundError
from data.schedule_repository import ScheduleRepository
from data.tables import MedicationRow

# Import Models.
from models.medication import Medication

# Import Validators.
from validators.medication_validator import MedicationValidator


class MedicationRepositoryProtocol(Protocol):
    """Outlines what a Medication repository must implement."""

    def add(self, medication: Medication) -> Medication: ...
    def get_all(self) -> list[Medication]: ...
    def get_by_id(self, medication_id: str) -> Medication: ...
    def update(self, medication: Medication) -> Medication: ...
    def delete(self, medication_id: str) -> None: ...


class MedicationRepository(MedicationRepositoryProtocol):
    """PostgreSQL-backed repository for Medication objects."""

    def __init__(self, session: Session, schedule_repo: ScheduleRepository, user_id: str):
        self.session = session
        self.schedule_repo = schedule_repo
        self.user_id = user_id

    def add(self, medication: Medication) -> Medication:
        """Validate and insert a new medication (and its schedules)."""

        # Medication.id defaults to "" and the UI never sets it:
        # the repository assigns one (the original code failed validation here).
        if not medication.id:
            medication.id = str(uuid.uuid4())

        MedicationValidator.validate(medication)

        try:
            # The medication goes first: schedules reference it (foreign key).
            self.session.add(
                MedicationRow(
                    id=medication.id,
                    user_id=self.user_id,
                    name=medication.name,
                    description=medication.description,
                    dosage=medication.dosage,
                    notes=medication.notes,
                    is_active=medication.is_active,
                    created_at=medication.created_at,
                    updated_at=medication.updated_at,
                )
            )
            self.session.flush()
            for sched in medication.schedule:
                sched.medication_id = medication.id
                self.schedule_repo.add(sched, commit=False)
            self.session.commit()
        except SQLAlchemyError as e:
            self.session.rollback()
            raise DatabaseError(f"Failed to insert medication: {e}") from e

        return medication

    def get_all(self) -> list[Medication]:
        """Return all medications from the database."""

        rows = self.session.scalars(
            select(MedicationRow)
            .where(MedicationRow.user_id == self.user_id)
            .order_by(MedicationRow.created_at)
        ).all()
        return [self._to_model(row) for row in rows]

    def get_by_id(self, medication_id: str) -> Medication:
        """Return a single medication by ID, or raise NotFoundError if not found."""

        return self._to_model(self._get_row(medication_id))

    def update(self, medication: Medication) -> Medication:
        """Validate and update an existing medication."""

        MedicationValidator.validate(medication)

        row = self._get_row(medication.id)

        try:
            # Replace schedules only when new ones are sent (same rule as before).
            if medication.schedule:
                self.schedule_repo.delete_by_medication(medication.id, commit=False)
                for sched in medication.schedule:
                    sched.medication_id = medication.id
                    self.schedule_repo.add(sched, commit=False)

            medication.mark_updated()
            row.name = medication.name
            row.description = medication.description
            row.dosage = medication.dosage
            row.notes = medication.notes or ""
            row.is_active = medication.is_active
            row.updated_at = medication.updated_at
            self.session.commit()
        except SQLAlchemyError as e:
            self.session.rollback()
            raise DatabaseError(f"Failed to update medication: {e}") from e

        return self.get_by_id(medication.id)

    def delete(self, medication_id: str) -> None:
        """Delete a medication by ID (its schedules are removed by ON DELETE CASCADE)."""

        self.session.execute(
            delete(MedicationRow).where(
                MedicationRow.id == medication_id, MedicationRow.user_id == self.user_id
            )
        )
        self.session.commit()

    # Internal helper methods.
    def _get_row(self, medication_id: str) -> MedicationRow:
        row = self.session.scalars(
            select(MedicationRow).where(
                MedicationRow.id == medication_id, MedicationRow.user_id == self.user_id
            )
        ).first()
        if row is None:
            raise NotFoundError(f"medication with id {medication_id} not found")
        return row

    def _to_model(self, row: MedicationRow) -> Medication:
        """Convert a database row into a Medication dataclass."""

        return Medication(
            id=row.id,
            name=row.name,
            description=row.description or "",
            dosage=row.dosage or "",
            notes=row.notes or "",
            is_active=row.is_active,
            created_at=row.created_at,
            updated_at=row.updated_at or datetime.now(UTC),
            schedule=self.schedule_repo.get_by_medication(row.id),
        )
