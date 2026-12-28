from typing import Any

import flet as ft

from api_client.client import ApiError
from screens.appointment_form import AppointmentForm
from screens.medication_form import save_bar
from ui import components as ui
from ui.layout import app_view
from ui.theme import colors


def edit_appointment_view(page: Any, appointment_id: str) -> ft.View:
    """Editar o eliminar una cita."""

    appt = page.appointment_repo.get_by_id(appointment_id)

    if appt is None:
        return app_view(
            page,
            "/edit_appointment",
            selected="citas",
            title="Cita no encontrada",
            back=page.show_appointments,
            body=[ui.empty_state("calendar3", "Cita no encontrada", "Puede que ya haya sido eliminada.")],
        )

    form = AppointmentForm(appt)

    def save_changes(e):
        try:
            page.appointment_repo.update(form.fill(appt))
        except ApiError as error:
            ui.notify(page, str(error), "danger")
            return
        page.show_appointments()
        ui.notify(page, "Cita actualizada")

    def delete_appointment(e):
        page.appointment_repo.delete(appt.id)
        page.show_appointments()
        ui.notify(page, "Cita eliminada")

    return app_view(
        page,
        "/edit_appointment",
        selected="citas",
        title="Editar cita",
        back=page.show_appointments,
        actions=[ui.icon_button("trash3", delete_appointment, "Eliminar cita", color=colors().danger)],
        body=form.controls(),
        bottom_bar=save_bar(page.show_appointments, save_changes, "Guardar cambios"),
    )
