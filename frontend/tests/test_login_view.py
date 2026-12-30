"""Pruebas de la pantalla de acceso con una página y una API simuladas."""

import flet as ft

from api_client.client import UnauthorizedError
from screens.login_view import SECURITY_QUESTIONS, login_view
from ui.theme import colors


class FakeAuth:
    def __init__(self):
        self.calls = []
        self.fail_with = None

    def _record(self, *call):
        if self.fail_with:
            raise self.fail_with
        self.calls.append(call)

    def login(self, username, password):
        self._record("login", username, password)

    def register(self, username, password, question, answer):
        self._record("register", username, password, question, answer)

    def get_security_question(self, username):
        self._record("question", username)
        return "¿En qué ciudad naciste?"

    def reset_password(self, username, answer, new_password):
        self._record("reset", username, answer, new_password)


class FakePage:
    def __init__(self):
        self.db = type("Db", (), {"auth": FakeAuth()})()
        self.opened = []

    def update(self):
        pass

    def open(self, control):
        self.opened.append(control)


def walk(control):
    yield control
    children = list(getattr(control, "controls", None) or [])
    content = getattr(control, "content", None)
    if isinstance(content, ft.Control):
        children.append(content)
    for child in children:
        yield from walk(child)


class Screen:
    def __init__(self):
        self.page = FakePage()
        self.entered = []
        self.view = login_view(self.page, on_success=lambda: self.entered.append(True))

    @property
    def auth(self) -> FakeAuth:
        return self.page.db.auth

    def _all(self, kind):
        return [c for root in self.view.controls for c in walk(root) if isinstance(c, kind)]

    def field(self, label: str) -> ft.TextField:
        return next(f for f in self._all(ft.TextField) if f.label == label)

    def fill(self, **values):
        for label, value in values.items():
            self.field(label.replace("_", " ")).value = value

    def click(self, label: str):
        for kind in (ft.FilledButton, ft.TextButton):
            for button in self._all(kind):
                texts = [t.value for t in walk(button.content) if isinstance(t, ft.Text)]
                if label in texts:
                    return button.on_click(None)
        raise AssertionError(f"No hay un botón '{label}'")

    @property
    def error(self) -> str | None:
        shown = [
            t.value
            for t in self._all(ft.Text)
            if t.color == colors().danger and t.visible and t.value
        ]
        return shown[-1] if shown else None

    @property
    def title(self) -> str:
        return next(t.value for t in self._all(ft.Text) if t.size == 22 and t.value != "Health Tracker")


def test_login_calls_the_api_and_enters():
    screen = Screen()
    screen.fill(Usuario="ana", Contraseña="clave-segura-1")
    screen.click("Ingresar")

    assert screen.auth.calls == [("login", "ana", "clave-segura-1")]
    assert screen.entered == [True]


def test_login_requires_both_fields():
    screen = Screen()
    screen.click("Ingresar")

    assert screen.auth.calls == []
    assert screen.entered == []


def test_login_shows_the_api_error_and_does_not_enter():
    screen = Screen()
    screen.auth.fail_with = UnauthorizedError("Usuario o contraseña incorrectos.")
    screen.fill(Usuario="ana", Contraseña="mala")
    screen.click("Ingresar")

    assert screen.entered == []
    assert screen.error == "Usuario o contraseña incorrectos."


def test_password_fields_hide_the_text():
    screen = Screen()
    assert screen.field("Contraseña").password is True


def test_register_flow():
    screen = Screen()
    screen.click("Crear cuenta")
    assert screen.title == "Crear cuenta"

    screen.fill(Usuario="ana", Contraseña="clave-segura-1", Respuesta="Bogotá")
    screen.field("Repite la contraseña").value = "clave-segura-1"
    screen.click("Crear cuenta")

    assert screen.auth.calls == [
        ("register", "ana", "clave-segura-1", SECURITY_QUESTIONS[0], "Bogotá")
    ]
    assert screen.entered == [True]


def test_register_checks_passwords_before_calling_the_api():
    screen = Screen()
    screen.click("Crear cuenta")

    screen.fill(Usuario="ana", Contraseña="corta", Respuesta="Bogotá")
    screen.field("Repite la contraseña").value = "corta"
    screen.click("Crear cuenta")
    assert "al menos 8 caracteres" in screen.error

    screen.fill(Contraseña="clave-segura-1")
    screen.field("Repite la contraseña").value = "otra-distinta-1"
    screen.click("Crear cuenta")
    assert screen.error == "Las contraseñas no coinciden."

    assert screen.auth.calls == []
    assert screen.entered == []


def test_recover_password_flow_returns_to_login():
    screen = Screen()
    screen.click("¿Olvidaste tu contraseña?")
    screen.fill(Usuario="Ana")
    screen.click("Continuar")

    # Paso 2: sale la pregunta y se pone la clave nueva.
    assert "¿En qué ciudad naciste?" in [t.value for t in screen._all(ft.Text)]
    screen.field("Tu respuesta").value = "Bogotá"
    screen.field("Nueva contraseña").value = "nueva-clave-2"
    screen.field("Repite la nueva contraseña").value = "nueva-clave-2"
    screen.click("Cambiar contraseña")

    assert screen.auth.calls == [("question", "Ana"), ("reset", "Ana", "Bogotá", "nueva-clave-2")]
    assert screen.title == "Ingresar"
    assert screen.field("Usuario").value == "ana"
    assert screen.entered == []  # recuperar no inicia sesión
    assert len(screen.page.opened) == 1
