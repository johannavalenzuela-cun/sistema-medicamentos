"""Cada usuario solo ve lo suyo. Horarios, recordatorios y tomas son del dueño del medicamento."""

from sqlalchemy import Select, select
from sqlalchemy.orm import Session

from data.errors import NotFoundError
from data.tables import MedicationRow


def owned_medication_ids(user_id: str) -> Select:
    return select(MedicationRow.id).where(MedicationRow.user_id == user_id)


def require_owned_medication(session: Session, user_id: str, medication_id: str) -> None:
    """Si el medicamento no existe o es de otro, responde igual: no encontrado."""

    found = session.scalar(
        select(MedicationRow.id).where(
            MedicationRow.id == medication_id, MedicationRow.user_id == user_id
        )
    )
    if found is None:
        raise NotFoundError(f"medication with id {medication_id} not found")
