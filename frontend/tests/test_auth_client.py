"""Pruebas de la sesión en el cliente HTTP, con una API simulada."""

import json

import httpx
import pytest

from api_client.client import ApiClient, ApiError, UnauthorizedError

TOKEN_JSON = {"access_token": "token-123", "token_type": "bearer", "username": "ana"}


def make_client(handler) -> ApiClient:
    client = ApiClient("http://api.test")
    client.http.client = httpx.Client(
        base_url="http://api.test", transport=httpx.MockTransport(handler)
    )
    return client


def test_login_stores_token_and_sends_it_in_next_requests():
    seen = []

    def handler(request: httpx.Request):
        seen.append(request.headers.get("Authorization"))
        if request.url.path == "/auth/login":
            return httpx.Response(200, json=TOKEN_JSON)
        return httpx.Response(200, json=[])

    client = make_client(handler)
    assert client.auth.is_logged_in is False

    client.auth.login("ana", "clave-segura-1")
    client.medications.get_all()

    assert client.auth.is_logged_in is True
    assert client.auth.username == "ana"
    assert seen == [None, "Bearer token-123"]


def test_register_sends_question_and_answer_and_starts_session():
    sent = {}

    def handler(request: httpx.Request):
        sent.update(json.loads(request.read()))
        return httpx.Response(201, json=TOKEN_JSON)

    client = make_client(handler)
    client.auth.register("ana", "clave-segura-1", "¿Ciudad?", "Bogotá")

    assert sent == {
        "username": "ana",
        "password": "clave-segura-1",
        "security_question": "¿Ciudad?",
        "security_answer": "Bogotá",
    }
    assert client.auth.is_logged_in is True


def test_wrong_credentials_raise_with_the_api_message():
    client = make_client(
        lambda request: httpx.Response(401, json={"detail": "Usuario o contraseña incorrectos."})
    )

    with pytest.raises(UnauthorizedError, match="Usuario o contraseña incorrectos"):
        client.auth.login("ana", "mala")
    assert client.auth.is_logged_in is False


def test_logout_stops_sending_the_token():
    seen = []

    def handler(request: httpx.Request):
        seen.append(request.headers.get("Authorization"))
        return httpx.Response(200, json=TOKEN_JSON if request.url.path == "/auth/login" else [])

    client = make_client(handler)
    client.auth.login("ana", "clave-segura-1")
    client.auth.logout()
    client.medications.get_all()

    assert seen[-1] is None
    assert client.auth.username is None


def test_expired_session_clears_token_and_notifies_once():
    calls = []

    def handler(request: httpx.Request):
        if request.url.path == "/auth/login":
            return httpx.Response(200, json=TOKEN_JSON)
        return httpx.Response(401, json={"detail": "Sesión no válida o vencida."})

    client = make_client(handler)
    client.http.on_session_expired = lambda: calls.append("expired")
    client.auth.login("ana", "clave-segura-1")

    with pytest.raises(UnauthorizedError):
        client.medications.get_all()
    # Sin sesión, otro 401 ya no avisa.
    with pytest.raises(UnauthorizedError):
        client.medications.get_all()

    assert calls == ["expired"]
    assert client.auth.is_logged_in is False


def test_recovery_calls():
    requests = []

    def handler(request: httpx.Request):
        requests.append((request.method, request.url.path, request.read()))
        if request.url.path == "/auth/security-question":
            return httpx.Response(200, json={"security_question": "¿Ciudad?"})
        return httpx.Response(204)

    client = make_client(handler)

    assert client.auth.get_security_question("ana") == "¿Ciudad?"
    client.auth.reset_password("ana", "Bogotá", "nueva-clave-2")

    method, path, body = requests[1]
    assert (method, path) == ("POST", "/auth/reset-password")
    assert json.loads(body) == {
        "username": "ana",
        "security_answer": "Bogotá",
        "new_password": "nueva-clave-2",
    }


def test_locked_account_shows_the_api_message():
    client = make_client(
        lambda request: httpx.Response(423, json={"detail": "Cuenta bloqueada por varios intentos fallidos."})
    )

    with pytest.raises(ApiError, match="Cuenta bloqueada"):
        client.auth.login("ana", "clave-segura-1")
