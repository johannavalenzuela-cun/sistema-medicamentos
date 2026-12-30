import flet as ft

# Cliente HTTP del backend (reemplaza la base SQLite local).
from api_client.client import ApiClient

# Import screens.
from screens.add_appointment_view import add_appointment_view
from screens.add_medication_view import add_medication_view
from screens.add_schedule_view import add_schedule_view
from screens.analytics_view import analytics_view
from screens.appointments_view import appointments_view
from screens.dashboard_view import dashboard_view
from screens.edit_appointment_view import edit_appointment_view
from screens.edit_medication_view import edit_medication_view
from screens.edit_schedule_view import edit_schedule_view
from screens.login_view import login_view
from screens.medications_view import medications_view
from screens.offline_view import offline_view
from screens.settings_view import settings_view
from screens.user_profile_view import user_profile_view

# Import services
from services.notification_service import NotificationService
from services.scheduler_service import SchedulerService

# Diseño: colores, fuentes y navegación adaptable.
from ui import components as ui
from ui import theme
from ui.layout import layout_mode

# Trying to silence the linter as the flet code accpets dynamic attributes.
from ui_types.typed_page import TypedPage


# App configuration
def main(page: TypedPage):
    """Construct the root UI and wire up Navigation/context."""

    page.__class__ = TypedPage
    page.title = "Health Tracker"
    page.padding = 0
    theme.setup(page)

    # Tamaño inicial de la ventana en escritorio (en web y móvil se ignora).
    page.window.width = 1180
    page.window.height = 780
    page.window.min_width = 360
    page.window.min_height = 600

    # Conexión con el backend (FastAPI + PostgreSQL).
    page.db = ApiClient()

    def show_login():
        page.views.clear()
        page.views.append(login_view(page, on_success=lambda: start_app(page)))
        page.update()

    def logout(message: str | None = None):
        if page.scheduler:
            page.scheduler.stop()
        page.on_resized = None
        page.db.auth.logout()
        show_login()
        if message:
            ui.notify(page, message, kind="info")

    page.logout = logout
    page.db.http.on_session_expired = lambda: logout("Tu sesión venció. Ingresa de nuevo.")

    if not page.db.is_online():
        # Muestra la pantalla de "sin conexión"; el botón Reintentar vuelve a probar.
        def retry():
            if page.db.is_online():
                show_login()
            else:
                page.views.clear()
                page.views.append(offline_view(page, retry))
                page.update()

        page.views.append(offline_view(page, retry))
        page.update()
        return

    show_login()


def start_app(page: TypedPage):
    """Arranca servicios y navegación cuando la sesión ya está iniciada."""

    # Notification service needs the page
    notifier = NotificationService(page, page.db.medications)

    # Background scheduler: consulta al backend los recordatorios pendientes.
    page.scheduler = SchedulerService(notifier=notifier, reminder_api=page.db.reminders)
    page.scheduler.start()

    # Router - handles navigation.
    current = {"view": None, "mode": None}

    def show(view_func):
        """Central for rendering views within the navigation flow."""

        current["view"] = view_func
        current["mode"] = layout_mode(page)
        view = view_func(page)
        page.views.clear()
        page.views.append(view)
        page.update()

    def refresh():
        """Vuelve a dibujar la pantalla actual (cambio de tamaño o de modo)."""

        if current["view"] is not None:
            show(current["view"])

    def on_resized(e):
        # Solo se redibuja al cruzar un punto de quiebre (celular/tablet/escritorio).
        if layout_mode(page) != current["mode"]:
            refresh()

    def set_dark_mode(dark: bool):
        theme.apply(page, dark)
        refresh()

    page.on_resized = on_resized
    page.set_dark_mode = set_dark_mode

    # Expose navigation functions to screens
    page.show_dashboard = lambda: show(dashboard_view)
    page.show_user_profile = lambda: show(user_profile_view)
    page.show_medications = lambda: show(medications_view)
    page.show_add_medication = lambda: show(add_medication_view)
    page.show_edit_medication = lambda med_id: show(
        lambda p: edit_medication_view(p, str(med_id)))
    page.show_appointments = lambda: show(appointments_view)
    page.show_add_appointment = lambda: show(add_appointment_view)
    page.show_edit_appointment = lambda appt_id: show(
        lambda p: edit_appointment_view(p, str(appt_id)))
    page.show_add_schedule = lambda med_id: show(
        lambda p: add_schedule_view(p, med_id)
    )
    page.show_edit_schedule = lambda sched_id: show(
        lambda p: edit_schedule_view(p, str(sched_id)))

    page.show_settings = lambda: show(settings_view)
    page.show_analytics = lambda: show(analytics_view)

    # Show services to screens, so screens can access repos/services if needed.
    page.appointment_repo = page.db.appointments
    page.medication_repo = page.db.medications
    page.notifier = notifier
    page.reminder_repo = page.db.reminders
    page.schedule_repo = page.db.schedules

    # Start at dashboard
    show(dashboard_view)


# Launch the app.
ft.app(main, assets_dir="assets")
