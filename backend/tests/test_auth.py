"""Pruebas de autenticación: registro, ingreso, recuperación y datos por usuario."""

import pytest
from sqlalchemy import select
from sqlalchemy.orm import Session

from config import settings
from data.tables import UserRow
from services.auth_service import normalize_answer
from services.security import create_token, hash_secret, read_token, verify_secret
from tests.conftest import ANSWER, PASSWORD, QUESTION, auth_header, register


def test_hash_is_not_the_password_and_verifies():
    hashed = hash_secret(PASSWORD)

    assert PASSWORD not in hashed
    assert hashed.startswith("$argon2")
    assert verify_secret(hashed, PASSWORD)
    assert not verify_secret(hashed, "otra-clave")


def test_same_password_gives_different_hashes():
    assert hash_secret(PASSWORD) != hash_secret(PASSWORD)


def test_verify_rejects_a_value_that_is_not_a_hash():
    assert not verify_secret("no-es-un-hash", PASSWORD)


def test_token_round_trip_and_tampering():
    token = create_token("user-1")

    assert read_token(token) == "user-1"
    assert read_token(token + "x") is None
    assert read_token("no-es-un-token") is None


def test_expired_token_is_rejected(monkeypatch):
    monkeypatch.setattr(settings, "token_minutes", -1)
    assert read_token(create_token("user-1")) is None


def test_answer_ignores_case_and_extra_spaces():
    assert normalize_answer("  Mi   PERRO ") == "mi perro"


def test_register_returns_token_and_stores_only_hashes(anon_client, engine):
    data = register(anon_client, username="  Ana.Maria ")

    assert data["username"] == "ana.maria"
    assert data["token_type"] == "bearer"

    with Session(engine) as session:
        user = session.scalars(select(UserRow)).one()
    assert user.password_hash != PASSWORD
    assert user.password_hash.startswith("$argon2")
    assert user.security_answer_hash.startswith("$argon2")
    assert ANSWER.lower() not in user.security_answer_hash


def test_register_rejects_duplicate_username(anon_client):
    register(anon_client)
    response = anon_client.post(
        "/auth/register",
        json={
            "username": "ANA",
            "password": PASSWORD,
            "security_question": QUESTION,
            "security_answer": ANSWER,
        },
    )
    assert response.status_code == 409


@pytest.mark.parametrize(
    "overrides",
    [
        {"username": "ab"},
        {"username": "con espacios"},
        {"password": "corta"},
        {"security_question": "   "},
        {"security_answer": " "},
    ],
)
def test_register_validation_errors_return_422(anon_client, overrides):
    body = {
        "username": "ana",
        "password": PASSWORD,
        "security_question": QUESTION,
        "security_answer": ANSWER,
    }
    body.update(overrides)

    response = anon_client.post("/auth/register", json=body)

    assert response.status_code == 422
    assert isinstance(response.json()["detail"], str)


def test_login_ok_and_me(anon_client):
    register(anon_client)

    response = anon_client.post("/auth/login", json={"username": "Ana", "password": PASSWORD})
    assert response.status_code == 200
    token = response.json()["access_token"]

    me = anon_client.get("/auth/me", headers=auth_header(token))
    assert me.json()["username"] == "ana"
    assert "password_hash" not in me.json()


def test_login_wrong_password_and_unknown_user_look_the_same(anon_client):
    register(anon_client)

    wrong = anon_client.post("/auth/login", json={"username": "ana", "password": "incorrecta"})
    unknown = anon_client.post("/auth/login", json={"username": "nadie", "password": PASSWORD})

    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()


def test_account_locks_after_too_many_failures(anon_client, monkeypatch):
    monkeypatch.setattr(settings, "max_failed_attempts", 3)
    register(anon_client)
    bad = {"username": "ana", "password": "incorrecta"}

    for _ in range(3):
        assert anon_client.post("/auth/login", json=bad).status_code == 401

    # Bloqueada: ni con la clave buena entra.
    good = {"username": "ana", "password": PASSWORD}
    assert anon_client.post("/auth/login", json=good).status_code == 423


def test_successful_login_resets_the_failure_count(anon_client, monkeypatch):
    monkeypatch.setattr(settings, "max_failed_attempts", 3)
    register(anon_client)
    bad = {"username": "ana", "password": "incorrecta"}
    good = {"username": "ana", "password": PASSWORD}

    anon_client.post("/auth/login", json=bad)
    anon_client.post("/auth/login", json=bad)
    assert anon_client.post("/auth/login", json=good).status_code == 200
    anon_client.post("/auth/login", json=bad)
    anon_client.post("/auth/login", json=bad)

    assert anon_client.post("/auth/login", json=good).status_code == 200


def test_security_question_endpoint(anon_client):
    register(anon_client)

    found = anon_client.get("/auth/security-question", params={"username": "ana"})
    assert found.json() == {"security_question": QUESTION}
    assert anon_client.get("/auth/security-question", params={"username": "nadie"}).status_code == 404


def test_reset_password_with_correct_answer(anon_client):
    register(anon_client)

    response = anon_client.post(
        "/auth/reset-password",
        json={"username": "ana", "security_answer": "  FIRULAIS ", "new_password": "nueva-clave-2"},
    )
    assert response.status_code == 204

    old = anon_client.post("/auth/login", json={"username": "ana", "password": PASSWORD})
    new = anon_client.post("/auth/login", json={"username": "ana", "password": "nueva-clave-2"})
    assert old.status_code == 401
    assert new.status_code == 200


def test_reset_password_with_wrong_answer_keeps_the_password(anon_client):
    register(anon_client)

    response = anon_client.post(
        "/auth/reset-password",
        json={"username": "ana", "security_answer": "otra", "new_password": "nueva-clave-2"},
    )
    assert response.status_code == 401

    login = anon_client.post("/auth/login", json={"username": "ana", "password": PASSWORD})
    assert login.status_code == 200


def test_reset_password_rejects_short_new_password(anon_client):
    register(anon_client)
    response = anon_client.post(
        "/auth/reset-password",
        json={"username": "ana", "security_answer": ANSWER, "new_password": "corta"},
    )
    assert response.status_code == 422


def test_wrong_answers_also_lock_the_account(anon_client, monkeypatch):
    monkeypatch.setattr(settings, "max_failed_attempts", 2)
    register(anon_client)
    bad = {"username": "ana", "security_answer": "otra", "new_password": "nueva-clave-2"}

    anon_client.post("/auth/reset-password", json=bad)
    anon_client.post("/auth/reset-password", json=bad)

    good = {**bad, "security_answer": ANSWER}
    assert anon_client.post("/auth/reset-password", json=good).status_code == 423


@pytest.mark.parametrize(
    "path",
    ["/medications", "/schedules", "/appointments", "/reminders", "/reminders/due",
     "/intake-logs", "/profile", "/auth/me"],
)
def test_protected_routes_require_a_session(anon_client, path):
    assert anon_client.get(path).status_code == 401
    assert anon_client.get(path, headers=auth_header("token-falso")).status_code == 401


def test_health_stays_public(anon_client):
    assert anon_client.get("/health").status_code == 200


def test_each_user_only_sees_their_own_data(anon_client):
    ana = auth_header(register(anon_client, "ana")["access_token"])
    luis = auth_header(register(anon_client, "luis")["access_token"])

    med = anon_client.post(
        "/medications", json={"name": "Ibuprofeno", "dosage": "400 mg"}, headers=ana
    ).json()
    schedule = anon_client.post(
        "/schedules",
        json={"medication_id": med["id"], "times": ["08:00"], "start_date": "2026-12-01"},
        headers=ana,
    ).json()
    appointment = anon_client.post(
        "/appointments",
        json={"title": "Control", "date": "2026-12-20", "time": "09:30"},
        headers=ana,
    ).json()
    anon_client.put("/profile", json={"name": "Ana"}, headers=ana)

    # Luis no ve nada de Ana...
    for path in ("/medications", "/schedules", "/appointments", "/reminders", "/intake-logs"):
        assert anon_client.get(path, headers=luis).json() == [], path
    assert anon_client.get("/profile", headers=luis).status_code == 404

    # ...ni lo puede leer, cambiar o borrar.
    assert anon_client.get(f"/medications/{med['id']}", headers=luis).status_code == 404
    assert anon_client.get(f"/schedules/{schedule['id']}", headers=luis).status_code == 404
    assert anon_client.get(f"/appointments/{appointment['id']}", headers=luis).status_code == 404
    assert anon_client.get(f"/medications/{med['id']}/schedules", headers=luis).json() == []
    update = anon_client.put(
        f"/medications/{med['id']}", json={"name": "Cambiado", "dosage": "1"}, headers=luis
    )
    assert update.status_code == 404
    anon_client.delete(f"/medications/{med['id']}", headers=luis)
    anon_client.delete(f"/schedules/{schedule['id']}", headers=luis)
    anon_client.delete(f"/appointments/{appointment['id']}", headers=luis)

    # Ni colgarle cosas a un medicamento ajeno.
    for path, body in (
        ("/schedules", {"medication_id": med["id"], "times": ["09:00"], "start_date": "2026-12-01"}),
        ("/reminders", {"medication_id": med["id"], "scheduled_id": schedule["id"]}),
        ("/intake-logs", {"medication_id": med["id"], "amount_taken": 1}),
    ):
        assert anon_client.post(path, json=body, headers=luis).status_code == 404, path

    # Lo de Ana sigue igual.
    assert anon_client.get(f"/medications/{med['id']}", headers=ana).json()["name"] == "Ibuprofeno"
    assert len(anon_client.get("/schedules", headers=ana).json()) == 1
    assert len(anon_client.get("/appointments", headers=ana).json()) == 1

    anon_client.put("/profile", json={"name": "Luis"}, headers=luis)
    assert anon_client.get("/profile", headers=ana).json()["name"] == "Ana"
    assert anon_client.get("/profile", headers=luis).json()["name"] == "Luis"
