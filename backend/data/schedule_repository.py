from __future__ import annotations

import uuid
from typing import Protocol

from sqlalchemy import delete, select
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy.orm import Session

# Import Data.
from data.errors import DatabaseError, NotFoundError
from data.ownership import owned_medication_ids, require_owned_medication
from data.tables import ScheduleRow

# Import Models.
from models.schedule import Schedule

# Import Validators.
from validators.schedule_validator import ScheduleValidator


class ScheduleRepositoryProtocol(Protocol):
    """Outlines what a Schedule repository must implement."""

    def add(self, schedule: Schedule) -> Schedule: ...
    def get_all(self) -> list[Schedule]: ...
    def get_by_id(self, schedule_id: str) -> Schedule: ...
    def get_by_medication(self, medication_id: str) -> list[Schedule]: ...
    def update(self, schedule: Schedule) -> Schedule: ...
    def delete(self, schedule_id: str) -> None: ...
    def delete_by_medication(self, medication_id: str) -> None: ...


class ScheduleRepository(ScheduleRepositoryProtocol):
    """PostgreSQL-backed repository for Schedule objects."""

    def __init__(self, session: Session, user_id: str):
        self.session = session
        self.user_id = user_id

    # CRUD operations. (Create, Read Update and Delete operations.)
    def add(self, schedule: Schedule, commit: bool = True) -> Schedule:
        """Save a new schedule and return the stored version."""

        # The UI sends an empty id: the repository assigns one.
        if not schedule.id:
            schedule.id = str(uuid.uuid4())

        ScheduleValidator.validate(schedule)
        require_owned_medication(self.session, self.user_id, schedule.medication_id)

        try:
            self.session.add(self._to_row(schedule))
            if commit:
                self.session.commit()
        except SQLAlchemyError as e:
            self.session.rollback()
            raise DatabaseError(f"Failed to insert schedule: {e}") from e

        return schedule

    def get_all(self) -> list[Schedule]:
        """Return a list of all schedules."""

        rows = self.session.scalars(self._owned()).all()
        return [self._to_model(row) for row in rows]

    def get_by_id(self, schedule_id: str) -> Schedule:
        """Fetch a schedule from the database."""

        return self._to_model(self._get_row(schedule_id))

    def get_by_medication(self, medication_id: str) -> list[Schedule]:
        """Return all schedules associated with a medication."""

        rows = self.session.scalars(
            self._owned()
            .where(ScheduleRow.medication_id == medication_id)
            .order_by(ScheduleRow.created_at)
        ).all()
        return [self._to_model(row) for row in rows]

    def update(self, schedule: Schedule) -> Schedule:
        """Overwrite the stored Schedule with the new state."""

        ScheduleValidator.validate(schedule)

        row = self._get_row(schedule.id)

        row.times = schedule.times
        row.frequency = schedule.frequency
        row.days_of_week = schedule.days_of_week
        row.start_date = schedule.start_date
        row.end_date = schedule.end_date
        row.is_active = schedule.is_active

        try:
            self.session.commit()
        except SQLAlchemyError as e:
            self.session.rollback()
            raise DatabaseError(f"Failed to update schedule: {e}") from e

        return schedule

    def delete(self, schedule_id: str) -> None:
        """Delete a schedule from the database."""

        self.session.execute(
            delete(ScheduleRow).where(
                ScheduleRow.id == schedule_id,
                ScheduleRow.medication_id.in_(owned_medication_ids(self.user_id)),
            )
        )
        self.session.commit()

    def delete_by_medication(self, medication_id: str, commit: bool = True) -> None:
        """Delete every schedule associated with the given medication."""

        self.session.execute(
            delete(ScheduleRow).where(
                ScheduleRow.medication_id == medication_id,
                ScheduleRow.medication_id.in_(owned_medication_ids(self.user_id)),
            )
        )
        if commit:
            self.session.commit()

    # Internal helpers.
    def _owned(self):
        return select(ScheduleRow).where(
            ScheduleRow.medication_id.in_(owned_medication_ids(self.user_id))
        )

    def _get_row(self, schedule_id: str) -> ScheduleRow:
        row = self.session.scalars(self._owned().where(ScheduleRow.id == schedule_id)).first()
        if row is None:
            raise NotFoundError(f"Schedule with id {schedule_id} not found")
        return row

    @staticmethod
    def _to_row(schedule: Schedule) -> ScheduleRow:
        return ScheduleRow(
            id=schedule.id,
            medication_id=schedule.medication_id,
            times=schedule.times,
            days_of_week=schedule.days_of_week,
            frequency=schedule.frequency,
            start_date=schedule.start_date,
            end_date=schedule.end_date,
            is_active=schedule.is_active,
            created_at=schedule.created_at,
        )

    @staticmethod
    def _to_model(row: ScheduleRow) -> Schedule:
        return Schedule(
            id=row.id,
            medication_id=row.medication_id,
            times=list(row.times or []),
            frequency=row.frequency,
            days_of_week=list(row.days_of_week or []),
            start_date=row.start_date,
            end_date=row.end_date,
            is_active=row.is_active,
            created_at=row.created_at,
        )
