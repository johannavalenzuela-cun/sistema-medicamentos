from typing import Any

import flet as ft

from ui import components as ui
from ui.formatting import long_date, month_short, short_date, times_summary, upcoming
from ui.formatting import today as local_today
from ui.layout import Fab, app_view


def dashboard_view(page: Any) -> ft.View:
    """Pantalla de inicio: resumen de medicamentos y próximas citas."""

    today = local_today()
    meds = page.medication_repo.get_all()
    active_meds = [m for m in meds if m.is_active]
    active_schedules = [s for m in active_meds for s in m.schedule if s.is_active]
    next_appointments = upcoming(page.appointment_repo.get_all(), today)
    profile = page.db.user_profile.get_profile()
    # Si el perfil aún no tiene nombre, se saluda con el usuario de la cuenta.
    name = (profile.name or "").split(" ")[0] if profile else ""
    name = name or page.db.auth.username or ""

    stats = ft.ResponsiveRow(
        [
            ui.stat_card("Medicamentos activos", str(len(active_meds)), col={"xs": 6, "md": 3}),
            ui.stat_card("Horarios activos", str(len(active_schedules)), col={"xs": 6, "md": 3}),
            ui.stat_card("Citas próximas", str(len(next_appointments)), col={"xs": 6, "md": 3}),
            ui.stat_card(
                "Próxima cita",
                short_date(next_appointments[0][0]) if next_appointments else "Sin citas",
                col={"xs": 6, "md": 3},
            ),
        ],
        spacing=12,
        run_spacing=12,
    )

    # Medicamentos activos (máximo 4).
    if active_meds:
        med_rows = [
            ui.card(
                ft.Row(
                    [
                        ui.icon_tile("capsule", size=40),
                        ft.Column(
                            [
                                ui.text(med.name, strong=True),
                                ui.muted(f"{med.dosage} · {times_summary([t for s in med.schedule for t in s.times])}"),
                            ],
                            spacing=2,
                            expand=True,
                        ),
                        ui.chip("Activo", "success"),
                    ],
                    spacing=12,
                ),
                padding=12,
                on_click=lambda e, m=med: page.show_edit_medication(m.id),
            )
            for med in active_meds[:4]
        ]
    else:
        med_rows = [ui.empty_state("capsule", "Sin medicamentos activos", "Agrega tu primer medicamento.")]

    # Próximas citas (máximo 3).
    if next_appointments:
        appt_rows = [
            ui.card(
                ft.Row(
                    [
                        ui.date_tile(month_short(day), f"{day.day:02d}"),
                        ft.Column(
                            [ui.text(appt.title, strong=True), ui.muted(" · ".join(filter(None, [appt.time, appt.location])))],
                            spacing=2,
                            expand=True,
                        ),
                    ],
                    spacing=12,
                ),
                padding=12,
                on_click=lambda e, a=appt: page.show_edit_appointment(a.id),
            )
            for day, appt in next_appointments[:3]
        ]
    else:
        appt_rows = [ui.empty_state("calendar3", "No tienes citas próximas", "Agenda una desde la sección Citas.")]

    columns = ft.ResponsiveRow(
        [
            ft.Column([ui.section_title("Tus medicamentos"), *med_rows], spacing=10, col={"xs": 12, "lg": 7}),
            ft.Column([ui.section_title("Próximas citas"), *appt_rows], spacing=10, col={"xs": 12, "lg": 5}),
        ],
        spacing=24,
        run_spacing=24,
        vertical_alignment=ft.CrossAxisAlignment.START,
    )

    return app_view(
        page,
        "/",
        selected="inicio",
        title=f"Hola, {name}" if name else "Hola",
        subtitle=long_date(today),
        body=[stats, columns],
        fab=Fab("Agregar medicamento", page.show_add_medication),
    )
