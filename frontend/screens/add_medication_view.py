from typing import Any

import flet as ft

from api_client.client import ApiError
from screens.medication_form import MedicationForm, save_bar
from ui import components as ui
from ui.layout import app_view


def add_medication_view(page: Any) -> ft.View:
    """Formulario para registrar un medicamento nuevo."""

    form = MedicationForm()

    def save_medication(e):
        """Guarda el medicamento en el backend y vuelve a la lista."""

        # Critical: force Flet to sync TextField values.
        page.update()

        try:
            page.medication_repo.add(form.to_medication(schedule=[]))
        except ApiError as error:
            ui.notify(page, str(error), "danger")
            return
        page.show_medications()
        ui.notify(page, "Medicamento guardado")

    return app_view(
        page,
        "/add_medication",
        selected="medicamentos",
        title="Agregar medicamento",
        back=page.show_medications,
        body=form.controls(),
        bottom_bar=save_bar(page.show_medications, save_medication, "Guardar medicamento"),
    )
