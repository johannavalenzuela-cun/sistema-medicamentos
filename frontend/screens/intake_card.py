"""Tarjeta para marcar una dosis como tomada y ver las últimas tomas (RF-10)."""

from datetime import UTC, datetime

import flet as ft

from api_client.client import ApiError
from models.intake_log import IntakeLog
from ui import components as ui

# Cuántas tomas recientes se muestran.
RECENT_LOGS = 5


def intake_card(page, med_id: str) -> ft.Container:
    """Botón para registrar la toma de ahora y lista de las últimas tomas."""

    history = ft.Column(spacing=4)

    def load_history():
        try:
            logs = page.db.intake_logs.get_by_medication(med_id)
        except ApiError:
            logs = []
        logs.sort(key=lambda log: log.taken_time, reverse=True)
        if logs:
            history.controls = [ui.muted(f"Tomada el {_local_time(log.taken_time)}", size=14) for log in logs[:RECENT_LOGS]]
        else:
            history.controls = [ui.muted("Aún no has registrado tomas.", size=14)]

    def mark_taken(e):
        log = IntakeLog(medication_id=med_id, taken_time=datetime.now(UTC), amount_taken=1.0)
        try:
            page.db.intake_logs.add(log)
        except ApiError as error:
            ui.notify(page, str(error), kind="danger")
            return
        load_history()
        history.update()
        ui.notify(page, "Dosis registrada")

    load_history()
    return ui.card(
        ft.Column(
            [
                ui.section_title("Tomas"),
                ft.Row([ui.icon_tile("check-lg", size=40), ft.Column([ui.text("Últimas tomas", strong=True), history], spacing=4, expand=True)], spacing=12),
                ft.Row([ui.button("Marcar dosis como tomada", mark_taken, icon_name="check-lg")]),
            ],
            spacing=12,
        )
    )


def _local_time(value: datetime) -> str:
    """Fecha y hora en la zona del equipo, por ejemplo 18/12/2026 08:05."""

    return value.astimezone().strftime("%d/%m/%Y %H:%M")
