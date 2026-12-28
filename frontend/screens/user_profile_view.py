from typing import Any

import flet as ft

from api_client.client import ApiError

# Import Models.
from models.user_profile import UserProfile
from screens.settings_view import app_settings_card
from ui import components as ui
from ui.layout import app_view, form_width, layout_mode
from ui.theme import FONT_HEADING, colors


def _initials(name: str | None) -> str:
    parts = [p for p in (name or "").split() if p]
    return "".join(p[0] for p in parts[:2]).upper() or "?"


def user_profile_view(page: Any) -> ft.View:
    """Perfil del usuario, preferencias y (en el celular) opciones de la app."""

    # Load default profile.
    profile = page.db.user_profile.get_profile()
    if profile is None:
        profile = UserProfile(
            name=None,
            timezone="UTC",
            preferred_units={},
            date_of_birth=None,
            emergency_contact=None,
            notes=None,
        )
        page.db.user_profile.save_profile(profile)

    units = profile.preferred_units or {}

    # Form fields
    name_field = ui.field("Nombre", profile.name)
    dob_field = ui.field("Fecha de nacimiento (AAAA-MM-DD)", profile.date_of_birth)
    timezone_field = ui.field("Zona horaria", profile.timezone)
    weight_units = ui.Segmented([("kg", "kg"), ("lbs", "lb")], units.get("weight", "kg"))
    height_units = ui.Segmented([("cm", "cm"), ("ft/in", "ft/in")], units.get("height", "cm"))
    emergency_contact_field = ui.field("Contacto de emergencia", profile.emergency_contact)
    notes_field = ui.field("Notas de salud", profile.notes, multiline=True)

    def save_changes(e):
        """Guarda los cambios del perfil."""

        updated = UserProfile(
            name=name_field.value,
            timezone=timezone_field.value or "",
            preferred_units={"weight": weight_units.value or "kg", "height": height_units.value or "cm"},
            date_of_birth=dob_field.value,
            emergency_contact=emergency_contact_field.value,
            notes=notes_field.value,
        )
        try:
            page.db.user_profile.save_profile(updated)
        except ApiError as error:
            ui.notify(page, str(error), "danger")
            return
        page.show_user_profile()
        ui.notify(page, "Perfil actualizado")

    def reset_profile(e):
        """Restablece el perfil a los valores predeterminados."""

        page.db.user_profile.save_profile(
            UserProfile(
                name="",
                timezone="UTC",
                preferred_units={"height": "cm", "weight": "kg"},
                date_of_birth="",
                emergency_contact="",
                notes="",
            )
        )
        page.show_user_profile()
        ui.notify(page, "Perfil restablecido a los valores predeterminados", kind="info")

    c = colors()
    header = ui.card(
        ft.Row(
            [
                ft.Container(
                    content=ft.Text(_initials(profile.name), size=22, font_family=FONT_HEADING, color=c.on_primary),
                    width=64,
                    height=64,
                    border_radius=999,
                    bgcolor=c.primary,
                    alignment=ft.alignment.center,
                ),
                ft.Column(
                    [ui.heading(profile.name or "Sin nombre", size=20), ui.muted(f"Zona horaria: {profile.timezone or 'UTC'}")],
                    spacing=2,
                    expand=True,
                ),
            ],
            spacing=16,
        ),
        padding=18,
    )

    sections: list[ft.Control] = [
        header,
        ui.overline("Tu información"),
        name_field,
        ft.ResponsiveRow(
            [ft.Container(dob_field, col={"xs": 12, "sm": 6}), ft.Container(timezone_field, col={"xs": 12, "sm": 6})],
            spacing=12,
            run_spacing=14,
        ),
        ui.overline("Unidades"),
        ft.ResponsiveRow(
            [
                ft.Column([ui.text("Peso", size=14, strong=True), weight_units], spacing=6, col={"xs": 12, "sm": 6}),
                ft.Column([ui.text("Estatura", size=14, strong=True), height_units], spacing=6, col={"xs": 12, "sm": 6}),
            ],
            spacing=12,
            run_spacing=14,
        ),
        ui.overline("Emergencia y notas"),
        emergency_contact_field,
        notes_field,
    ]

    # En el celular no hay botón de Configuración: sus opciones van aquí.
    if layout_mode(page) == "mobile":
        sections += [ui.overline("Configuración de la app"), app_settings_card(page)]

    sections += [
        ui.overline("Cuenta"),
        ui.muted(f"Sesión iniciada como {page.db.auth.username}", size=14),
        ft.Row(
            [
                ui.button("Cerrar sesión", lambda e: page.logout(), kind="secondary", icon_name="box-arrow-right"),
                ui.button("Restablecer perfil", reset_profile, kind="danger", icon_name="arrow-counterclockwise"),
            ],
            wrap=True,
        ),
    ]

    return app_view(
        page,
        "/user_profile",
        selected="perfil",
        title="Perfil",
        body=[ft.ResponsiveRow([ft.Column(sections, spacing=14, col=form_width())])],
        bottom_bar=ft.Row([ui.button("Guardar cambios", save_changes, icon_name="check-lg", expand=True)]),
    )
