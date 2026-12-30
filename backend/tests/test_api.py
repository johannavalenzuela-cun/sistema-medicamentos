"""Pruebas de integración de la API contra una base PostgreSQL de pruebas."""


def create_medication(client, **overrides):
    body = {"name": "Ibuprofeno", "dosage": "400 mg", "description": "Con comida"}
    body.update(overrides)
    response = client.post("/medications", json=body)
    assert response.status_code == 201, response.text
    return response.json()


def test_health(client):
    assert client.get("/health").json() == {"status": "ok"}


def test_medication_crud(client):
    med = create_medication(client)
    assert med["id"]  # el servidor asigna el id
    assert med["schedule"] == []

    # Se pueden crear varios (en el original el id vacío lo impedía).
    create_medication(client, name="Loratadina", dosage="10 mg")
    assert len(client.get("/medications").json()) == 2

    response = client.put(
        f"/medications/{med['id']}",
        json={"name": "Ibuprofeno", "dosage": "600 mg", "is_active": False},
    )
    assert response.status_code == 200
    assert response.json()["dosage"] == "600 mg"
    assert response.json()["is_active"] is False

    assert client.delete(f"/medications/{med['id']}").status_code == 204
    assert client.get(f"/medications/{med['id']}").status_code == 404


def test_medication_validation_error_returns_422(client):
    response = client.post("/medications", json={"name": "", "dosage": "1 mg"})
    assert response.status_code == 422
    assert "nombre" in response.json()["detail"]


def test_schedule_belongs_to_medication_and_cascades(client):
    med = create_medication(client)
    response = client.post(
        "/schedules",
        json={
            "medication_id": med["id"],
            "times": ["08:00", "20:00"],
            "days_of_week": [0, 2, 4],
            "start_date": "2026-12-01",
            "end_date": "2026-12-31",
        },
    )
    assert response.status_code == 201, response.text
    schedule = response.json()
    assert schedule["times"] == ["08:00:00", "20:00:00"]

    listed = client.get(f"/medications/{med['id']}").json()["schedule"]
    assert [s["id"] for s in listed] == [schedule["id"]]

    # Al borrar el medicamento, PostgreSQL borra sus horarios (ON DELETE CASCADE).
    client.delete(f"/medications/{med['id']}")
    assert client.get(f"/schedules/{schedule['id']}").status_code == 404


def test_schedule_requires_existing_medication(client):
    response = client.post(
        "/schedules",
        json={"medication_id": "no-existe", "times": ["08:00"], "start_date": "2026-12-01"},
    )
    assert response.status_code == 404


def test_appointment_crud(client):
    body = {"title": "Control", "date": "2026-12-20", "time": "09:30", "location": "EPS"}
    created = client.post("/appointments", json=body).json()

    updated = client.put(
        f"/appointments/{created['id']}", json={**body, "notes": "Llevar exámenes"}
    ).json()
    assert updated["notes"] == "Llevar exámenes"

    assert client.delete(f"/appointments/{created['id']}").status_code == 204
    assert client.get(f"/appointments/{created['id']}").status_code == 404


def test_intake_log_filter_by_medication(client):
    med = create_medication(client)
    other = create_medication(client, name="Otro")
    client.post("/intake-logs", json={"medication_id": med["id"], "amount_taken": 1})
    client.post("/intake-logs", json={"medication_id": other["id"], "amount_taken": 2})

    logs = client.get("/intake-logs", params={"medication_id": med["id"]}).json()
    assert [log["amount_taken"] for log in logs] == [1]


def test_profile_is_single_record_per_user(client):
    assert client.get("/profile").status_code == 404

    client.put("/profile", json={"name": "Ana", "preferred_units": {"weight": "kg"}})
    saved = client.put("/profile", json={"name": "Ana María"}).json()

    assert saved["name"] == "Ana María"
    assert client.get("/profile").json()["id"] == saved["id"]


def test_reminder_crud_and_due_endpoint(client):
    med = create_medication(client)
    schedule = client.post(
        "/schedules",
        json={"medication_id": med["id"], "times": ["08:00"], "start_date": "2026-12-01"},
    ).json()

    reminder = client.post(
        "/reminders",
        json={"medication_id": med["id"], "scheduled_id": schedule["id"]},
    )
    assert reminder.status_code == 201, reminder.text

    by_schedule = client.get("/reminders", params={"schedule_id": schedule["id"]}).json()
    assert len(by_schedule) == 1
    assert client.get("/reminders/due").status_code == 200
