"""Fixtures compartidas por las pruebas de integración de la API.

Usan TEST_DATABASE_URL (ver .env.example). Si la base no está disponible,
las pruebas se marcan como omitidas (skipped) en lugar de fallar.
"""

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker

from config import settings
from data.database import build_engine, get_session
from data.tables import Base
from main import app

PASSWORD = "clave-segura-1"
QUESTION = "¿Cómo se llamaba tu primera mascota?"
ANSWER = "Firulais"


def register(client: TestClient, username: str = "ana", **overrides) -> dict:
    body = {
        "username": username,
        "password": PASSWORD,
        "security_question": QUESTION,
        "security_answer": ANSWER,
    }
    body.update(overrides)
    response = client.post("/auth/register", json=body)
    assert response.status_code == 201, response.text
    return response.json()


def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


@pytest.fixture(scope="session")
def engine():
    test_engine = build_engine(settings.test_database_url)
    try:
        with test_engine.connect():
            pass
    except OperationalError:
        pytest.skip("Base de datos de pruebas no disponible (ver scripts/crear_bd.sql)")
    yield test_engine
    test_engine.dispose()


@pytest.fixture
def anon_client(engine):
    """Cliente sin sesión, con la base limpia."""

    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    TestSession = sessionmaker(bind=engine, expire_on_commit=False)

    def override_session():
        session = TestSession()
        try:
            yield session
        finally:
            session.close()

    app.dependency_overrides[get_session] = override_session
    # Sin "with": no se ejecuta el lifespan, que crearía tablas en la base real.
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture
def client(anon_client):
    """Cliente con la sesión de "ana"."""

    anon_client.headers.update(auth_header(register(anon_client)["access_token"]))
    return anon_client
