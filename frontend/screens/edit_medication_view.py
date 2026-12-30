import flet as ft

from api_client.client import ApiError
from screens.intake_card import intake_card
from screens.medication_form import MedicationForm, save_bar
from screens.reminder_card import reminder_card
from ui import components as ui
from ui.formatting import days_summary, times_summary
from ui.layout import app_view
from ui.theme import colors


def edit_medication_view(page, med_id: str) -> ft.View:
    """Editar un medicamento y ver o cambiar su horario."""

    med = page.medication_repo.get_by_id(med_id)

    # Un horario por medicamento.
    schedules = page.schedule_repo.get_by_medication(med_id)
    sched = schedules[0] if schedules else None

    form = MedicationForm(med)

    def save_medication(e):
        """Guarda los cambios y vuelve a la lista."""

        try:
            page.medication_repo.update(form.to_medication(id=med.id, created_at=med.created_at))
        except ApiError as error:
            ui.notify(page, str(error), "danger")
            return
        page.show_medications()
        ui.notify(page, "Medicamento actualizado")

    def delete_medication(e):
        """Elimina el medicamento (y su horario) y vuelve a la lista."""

        page.medication_repo.delete(med.id)
        page.schedule_repo.delete_by_medication(med.id)
        page.show_medications()
        ui.notify(page, "Medicamento eliminado")

    # Resumen del horario con el botón para agregarlo o editarlo.
    if sched:
        schedule_info = ft.Column(
            [
                ui.text(times_summary(sched.times), strong=True),
                ui.muted(f"{days_summary(sched.days_of_week)} · desde {sched.start_date.isoformat()}"),
            ],
            spacing=2,
            expand=True,
        )
        schedule_button = ui.button("Editar horario", lambda _: page.show_edit_schedule(med.id), kind="secondary", icon_name="pencil")
    else:
        schedule_info = ft.Column([ui.muted("Este medicamento aún no tiene horario.", size=14)], expand=True)
        schedule_button = ui.button("Agregar horario", lambda _: page.show_add_schedule(med.id), kind="secondary", icon_name="plus-lg")

    schedule_card = ui.card(
        ft.Column(
            [
                ui.section_title("Horario"),
                ft.Row([ui.icon_tile("clock", size=40), schedule_info], spacing=12),
                ft.Row([schedule_button]),
            ],
            spacing=12,
        ),
    )

    return app_view(
        page,
        "/edit_medication",
        selected="medicamentos",
        title="Editar medicamento",
        back=page.show_medications,
        actions=[ui.icon_button("trash3", delete_medication, "Eliminar medicamento", color=colors().danger)],
        body=form.controls(extra=[schedule_card, reminder_card(page, med.id, sched), intake_card(page, med.id)]),
        bottom_bar=save_bar(page.show_medications, save_medication, "Guardar cambios"),
    )
