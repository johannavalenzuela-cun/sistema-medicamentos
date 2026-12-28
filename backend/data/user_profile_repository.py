from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from data.tables import UserProfileRow

# Import Models.
from models.user_profile import UserProfile
from validators.user_profile_validator import UserProfileValidator


class UserProfileRepository:
    """Handle loading and saving the user's profile."""

    def __init__(self, session: Session, user_id: str):
        self.session = session
        self.user_id = user_id

    def _get_row(self) -> UserProfileRow | None:
        return self.session.scalars(
            select(UserProfileRow).where(UserProfileRow.user_id == self.user_id)
        ).first()

    def get_profile(self) -> UserProfile | None:
        """Returns the stored UserProfile, or None if not set."""

        row = self._get_row()
        if row is None:
            return None

        return UserProfile(
            id=row.id,
            name=row.name,
            timezone=row.timezone,
            preferred_units=dict(row.preferred_units or {}),
            date_of_birth=row.date_of_birth,
            emergency_contact=row.emergency_contact,
            notes=row.notes,
            created_at=row.created_at,
            updated_at=row.updated_at,
        )

    def save_profile(self, profile: UserProfile) -> UserProfile:
        """Insert or update the user's profile."""

        UserProfileValidator.validate(profile)
        row = self._get_row()
        now = datetime.now(UTC)

        if row is None:
            row = UserProfileRow(
                id=profile.id, user_id=self.user_id, created_at=profile.created_at
            )
            self.session.add(row)

        row.name = profile.name
        row.timezone = profile.timezone
        row.preferred_units = profile.preferred_units
        row.date_of_birth = profile.date_of_birth
        row.emergency_contact = profile.emergency_contact
        row.notes = profile.notes
        row.updated_at = now

        self.session.commit()
        return self.get_profile()  # type: ignore[return-value]
