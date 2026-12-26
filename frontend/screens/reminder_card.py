"""Tarjeta del recordatorio de un medicamento (RF-08)."""

import flet as ft

from api_client.client import ApiError
from models.reminder import Reminder
from models.schedule import Schedule
from ui import components as ui

# Mismo límite que valida el backend: 24 horas.
MAX_OFFSET_MINUTES = 1440


def reminder_card(page, med_id: str, sched: Schedule | None) -> ft.Container:
    """Crea, cambia o apaga el aviso que llega antes de cada dosis."""

    if sched is None:
        return _card([ui.muted("Primero agrega un horario para poder crear un recordatorio.", size=14)])

    existing = page.reminder_repo.get_by_schedule(sched.id)
    saved = {"reminder": existing[0] if existing else None}
    current = saved["reminder"]

    enabled_row, enabled = ui.switch_row("Avisarme antes de cada dosis", current.enabled if current else True)
    minutes = ui.field(
        "Minutos antes de la dosis",
        str(current.reminder_offset_minutes if current else 10),
        hint="Entre 0 y 1440",
        keyboard_type=ft.KeyboardType.NUMBER,
    )

    def save_reminder(e):
        raw = (minutes.value or "").strip()
        if not raw.isdigit() or int(raw) > MAX_OFFSET_MINUTES:
            ui.notify(page, "Escribe los minutos como un número entre 0 y 1440.", kind="danger")
            return

        reminder = Reminder(
            medication_id=med_id,
            scheduled_id=sched.id,
            enabled=enabled.value,
            reminder_offset_minutes=int(raw),
        )
        try:
            if saved["reminder"]:
                reminder.id = saved["reminder"].id
                saved["reminder"] = page.reminder_repo.update(reminder)
            else:
                saved["reminder"] = page.reminder_repo.add(reminder)
        except ApiError as error:
            ui.notify(page, str(error), kind="danger")
            return
        ui.notify(page, "Recordatorio guardado")

    return _card(
        [
            ui.card(enabled_row, padding=0),
            minutes,
            ft.Row([ui.button("Guardar recordatorio", save_reminder, kind="secondary", icon_name="bell")]),
        ]
    )


def _card(content: list[ft.Control]) -> ft.Container:
    return ui.card(ft.Column([ui.section_title("Recordatorio"), *content], spacing=12))
