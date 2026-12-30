from typing import Any

import flet as ft

from api_client.client import ApiError
from models.appointment import Appointment
from screens.appointment_form import AppointmentForm
from screens.medication_form import save_bar
from ui import components as ui
from ui.layout import app_view


def add_appointment_view(page: Any) -> ft.View:
    """Formulario para agendar una cita."""

    form = AppointmentForm()

    def save_appointment(e):
        try:
            page.appointment_repo.add(form.fill(Appointment()))
            page.show_appointments()
            ui.notify(page, "Cita guardada")
        except ApiError as error:
            ui.notify(page, str(error), "danger")

    return app_view(
        page,
        "/add_appointment",
        selected="citas",
        title="Agregar cita",
        back=page.show_appointments,
        body=form.controls(),
        bottom_bar=save_bar(page.show_appointments, save_appointment, "Guardar cita"),
    )
