"""Reglas de validación de citas, perfil, descripción del medicamento y cantidad tomada."""

from datetime import date, timedelta

import pytest

from models.appointment import Appointment
from models.intake_log import IntakeLog
from models.medication import Medication
from models.user_profile import UserProfile
from validators.appointment_validator import (
    AppointmentValidationError,
    AppointmentValidator,
)
from validators.intake_log_validator import IntakeLogValidationError, IntakeLogValidator
from validators.medication_validator import (
    MedicationValidationError,
    MedicationValidator,
)
from validators.user_profile_validator import (
    UserProfileValidationError,
    UserProfileValidator,
)


def appointment(**changes) -> Appointment:
    data = {"id": "c1", "title": "Control", "date": "2027-01-15", "time": "09:30"}
    return Appointment(**{**data, **changes})


def test_valid_appointment_passes():
    AppointmentValidator.validate(appointment(location="EPS", notes="Llevar exámenes"))


@pytest.mark.parametrize(
    "changes",
    [
        {"title": ""},
        {"title": "   "},
        {"title": "x" * 101},
        {"date": "mañana"},
        {"date": "2027-02-30"},
        {"date": "15/01/2027"},
        {"time": "abc"},
        {"time": "25:00"},
        {"time": "09:70"},
        {"location": "x" * 151},
        {"notes": "x" * 501},
    ],
)
def test_invalid_appointment_is_rejected(changes):
    with pytest.raises(AppointmentValidationError):
        AppointmentValidator.validate(appointment(**changes))


def test_empty_profile_passes():
    UserProfileValidator.validate(UserProfile())


def test_full_profile_passes():
    UserProfileValidator.validate(
        UserProfile(
            name="Ana",
            timezone="America/Bogota",
            date_of_birth="1990-05-20",
            emergency_contact="Luis 300 123 4567",
            notes="Alergia a la penicilina",
        )
    )


@pytest.mark.parametrize(
    "changes",
    [
        {"name": "x" * 101},
        {"date_of_birth": "20/05/1990"},
        {"date_of_birth": "1990-13-01"},
        {"date_of_birth": (date.today() + timedelta(days=1)).isoformat()},
        {"date_of_birth": "1850-01-01"},
        {"timezone": ""},
        {"timezone": "Bogota"},
        {"emergency_contact": "x" * 101},
        {"notes": "x" * 501},
    ],
)
def test_invalid_profile_is_rejected(changes):
    with pytest.raises(UserProfileValidationError):
        UserProfileValidator.validate(UserProfile(**changes))


def test_medication_description_too_long_is_rejected():
    med = Medication(id="m1", name="Ibuprofeno", dosage="400 mg", description="x" * 501)
    with pytest.raises(MedicationValidationError):
        MedicationValidator.validate(med)


@pytest.mark.parametrize("amount", [0, -1])
def test_intake_amount_must_be_positive(amount):
    with pytest.raises(IntakeLogValidationError):
        IntakeLogValidator.validate(IntakeLog(medication_id="m1", amount_taken=amount))


def test_api_rejects_invalid_appointment(client):
    body = {"title": "Control", "date": "2027-02-30", "time": "09:30"}
    response = client.post("/appointments", json=body)
    assert response.status_code == 422
    assert "AAAA-MM-DD" in response.json()["detail"]
    assert client.get("/appointments").json() == []


def test_api_rejects_invalid_appointment_update(client):
    body = {"title": "Control", "date": "2027-01-15", "time": "09:30"}
    created = client.post("/appointments", json=body).json()
    response = client.put(f"/appointments/{created['id']}", json={**body, "time": "25:00"})
    assert response.status_code == 422
    assert client.get(f"/appointments/{created['id']}").json()["time"] == "09:30"


def test_api_rejects_invalid_profile(client):
    response = client.put("/profile", json={"name": "Ana", "timezone": "Bogota"})
    assert response.status_code == 422
    assert client.get("/profile").status_code == 404
