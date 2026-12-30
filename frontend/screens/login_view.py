"""Pantalla de acceso: ingresar, crear cuenta y recuperar la contraseña (sin correo)."""

from collections.abc import Callable

import flet as ft

from api_client.client import ApiError
from ui import components as ui
from ui.icons import icon
from ui.theme import FONT_BODY, FONT_HEADING, colors

SECURITY_QUESTIONS = [
    "¿Cómo se llamaba tu primera mascota?",
    "¿En qué ciudad naciste?",
    "¿Cómo se llamaba tu escuela primaria?",
    "¿Cuál era tu comida favorita de niño?",
    "¿Cuál es el segundo nombre de tu madre?",
]
MIN_PASSWORD_LENGTH = 8


def _password_field(label: str, on_submit: Callable | None = None) -> ft.TextField:
    return ui.field(label, password=True, can_reveal_password=True, on_submit=on_submit)


def _question_dropdown() -> ft.Dropdown:
    c = colors()
    return ft.Dropdown(
        label="Pregunta de seguridad",
        options=[ft.dropdown.Option(key=q, text=q) for q in SECURITY_QUESTIONS],
        value=SECURITY_QUESTIONS[0],
        expand=True,
        border_radius=ui.RADIUS_CONTROL,
        border_color=c.border,
        focused_border_color=c.primary,
        filled=True,
        fill_color=c.surface,
        text_style=ft.TextStyle(font_family=FONT_BODY, size=15, color=c.text),
        label_style=ft.TextStyle(font_family=FONT_BODY, color=c.text_muted),
    )


def login_view(page: ft.Page, on_success: Callable[[], None], username: str = "") -> ft.View:
    c = colors()
    auth = page.db.auth
    error_text = ui.text("", size=14, color=c.danger, visible=False)
    form = ft.Column(spacing=14, tight=True)

    def show_error(message: str):
        error_text.value = message
        error_text.visible = True
        page.update()

    def run(action: Callable[[], None]):
        try:
            action()
        except ApiError as e:
            show_error(str(e))

    def switch(build: Callable[[], list[ft.Control]]):
        error_text.visible = False
        form.controls = build()
        page.update()

    def link(label: str, build: Callable[[], list[ft.Control]]) -> ft.Control:
        return ui.button(label, lambda e: switch(build), kind="ghost")

    def main_button(label: str, on_click: Callable, icon_name: str) -> ft.Control:
        return ft.Row([ui.button(label, on_click, icon_name=icon_name, expand=True)])

    def login_form(prefill: str = "") -> list[ft.Control]:
        def submit(e=None):
            if not user.value.strip() or not password.value:
                return show_error("Escribe tu usuario y tu contraseña.")

            def login():
                auth.login(user.value, password.value)
                on_success()

            run(login)

        user = ui.field("Usuario", prefill, autofocus=not prefill, on_submit=submit)
        password = _password_field("Contraseña", on_submit=submit)
        password.autofocus = bool(prefill)
        return [
            ui.heading("Ingresar", size=22),
            user,
            password,
            main_button("Ingresar", submit, "box-arrow-in-right"),
            ft.Row(
                [link("Crear cuenta", register_form), link("¿Olvidaste tu contraseña?", recover_form)],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                wrap=True,
            ),
        ]

    def register_form() -> list[ft.Control]:
        def submit(e=None):
            if not user.value.strip():
                return show_error("Escribe un nombre de usuario.")
            if len(password.value) < MIN_PASSWORD_LENGTH:
                return show_error(f"La contraseña debe tener al menos {MIN_PASSWORD_LENGTH} caracteres.")
            if password.value != confirm.value:
                return show_error("Las contraseñas no coinciden.")
            if not answer.value.strip():
                return show_error("Escribe la respuesta a la pregunta de seguridad.")

            def register():
                auth.register(user.value, password.value, question.value, answer.value)
                on_success()

            run(register)

        user = ui.field("Usuario", autofocus=True, hint="Letras, números, punto o guion")
        password = _password_field("Contraseña")
        confirm = _password_field("Repite la contraseña")
        question = _question_dropdown()
        answer = ui.field("Respuesta", on_submit=submit)
        return [
            ui.heading("Crear cuenta", size=22),
            user,
            password,
            confirm,
            ui.muted(
                "La pregunta de seguridad sirve para recuperar tu contraseña si la olvidas. "
                "Elige una respuesta que solo tú conozcas.",
                size=14,
            ),
            ft.Row([question]),
            answer,
            main_button("Crear cuenta", submit, "person-plus"),
            ft.Row([link("Ya tengo cuenta", login_form)]),
        ]

    def recover_form() -> list[ft.Control]:
        """Paso 1: pedir el usuario."""

        def submit(e=None):
            if not user.value.strip():
                return show_error("Escribe tu usuario.")

            def find_question():
                question = auth.get_security_question(user.value)
                switch(lambda: answer_form(user.value, question))

            run(find_question)

        user = ui.field("Usuario", autofocus=True, on_submit=submit)
        return [
            ui.heading("Recuperar contraseña", size=22),
            ui.muted("Escribe tu usuario para ver tu pregunta de seguridad.", size=14),
            user,
            main_button("Continuar", submit, "arrow-right"),
            ft.Row([link("Volver a ingresar", login_form)]),
        ]

    def answer_form(username: str, question: str) -> list[ft.Control]:
        """Paso 2: responder y poner la clave nueva."""

        def submit(e=None):
            if not answer.value.strip():
                return show_error("Escribe la respuesta.")
            if len(password.value) < MIN_PASSWORD_LENGTH:
                return show_error(f"La contraseña debe tener al menos {MIN_PASSWORD_LENGTH} caracteres.")
            if password.value != confirm.value:
                return show_error("Las contraseñas no coinciden.")

            def reset():
                auth.reset_password(username, answer.value, password.value)
                switch(lambda: login_form(username.strip().lower()))
                ui.notify(page, "Contraseña actualizada. Ya puedes ingresar.")

            run(reset)

        answer = ui.field("Tu respuesta", autofocus=True)
        password = _password_field("Nueva contraseña")
        confirm = _password_field("Repite la nueva contraseña", on_submit=submit)
        return [
            ui.heading("Recuperar contraseña", size=22),
            ui.muted("Pregunta de seguridad", size=13),
            ui.text(question, size=16, strong=True),
            answer,
            password,
            confirm,
            main_button("Cambiar contraseña", submit, "check-lg"),
            ft.Row([link("Volver a ingresar", login_form)]),
        ]

    form.controls = login_form(username)

    brand = ft.Row(
        [
            ft.Container(
                content=icon("heart-pulse", size=20, color=c.on_primary),
                width=40,
                height=40,
                border_radius=10,
                bgcolor=c.primary,
                alignment=ft.alignment.center,
            ),
            ft.Text("Health Tracker", size=22, font_family=FONT_HEADING, color=c.text),
        ],
        spacing=12,
        alignment=ft.MainAxisAlignment.CENTER,
    )

    return ft.View(
        route="/login",
        bgcolor=c.background,
        padding=20,
        scroll=ft.ScrollMode.AUTO,
        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
        controls=[
            ft.Container(height=24),
            brand,
            ft.Container(height=8),
            ft.Container(
                width=440,
                content=ui.card(ft.Column([form, error_text], spacing=12, tight=True), padding=24),
            ),
        ],
    )
