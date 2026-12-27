import flet as ft

from api_client.client import ApiError
from screens.medication_form import save_bar
from screens.schedule_form import ScheduleForm
from ui import components as ui
from ui.layout import app_view
from ui.theme import colors


def edit_schedule_view(page, med_id: str) -> ft.View:
    """Editar (o crear, si no existe) el horario de un medicamento."""

    schedules = page.schedule_repo.get_by_medication(med_id)
    sched = schedules[0] if schedules else None
    form = ScheduleForm(med_id, sched)

    def back():
        page.show_edit_medication(med_id)

    def save_schedule(e):
        try:
            schedule_obj = form.to_schedule()
            if sched:
                page.schedule_repo.update(schedule_obj)
            else:
                page.schedule_repo.add(schedule_obj)
        except ValueError:
            ui.notify(page, "Revisa las horas (HH:MM) y las fechas (AAAA-MM-DD).", "danger")
            return
        except ApiError as error:
            ui.notify(page, str(error), "danger")
            return
        back()
        ui.notify(page, "Horario guardado")

    def delete_schedule(e):
        page.schedule_repo.delete_by_medication(med_id)
        back()
        ui.notify(page, "Horario eliminado")

    return app_view(
        page,
        "/edit_schedule",
        selected="medicamentos",
        title="Editar horario",
        back=back,
        actions=[ui.icon_button("trash3", delete_schedule, "Eliminar horario", color=colors().danger)],
        body=form.controls(),
        bottom_bar=save_bar(back, save_schedule, "Guardar horario"),
    )
