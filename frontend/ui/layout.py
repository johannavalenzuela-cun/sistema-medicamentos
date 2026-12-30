"""Armazón de cada pantalla con navegación adaptable al tamaño.

- Celular (menos de 600 px): barra inferior.
- Tablet (600 a 1023 px): riel lateral de íconos.
- Escritorio y web (1024 px o más): menú lateral con texto.
"""

from collections.abc import Callable
from dataclasses import dataclass

import flet as ft

from ui import components as ui
from ui.icons import icon
from ui.theme import DESKTOP_MIN_WIDTH, FONT_HEADING, TABLET_MIN_WIDTH, colors


@dataclass(frozen=True)
class NavItem:
    key: str
    label: str
    icon_name: str
    icon_selected: str
    go: str  # nombre de la función de navegación en la página (page.show_...)


NAV_ITEMS = [
    NavItem("inicio", "Inicio", "house", "house-fill", "show_dashboard"),
    NavItem("medicamentos", "Medicinas", "capsule", "capsule", "show_medications"),
    NavItem("citas", "Citas", "calendar3", "calendar3-fill", "show_appointments"),
    NavItem("perfil", "Perfil", "person", "person-fill", "show_user_profile"),
]
SETTINGS_ITEM = NavItem("configuracion", "Configuración", "gear", "gear-fill", "show_settings")


@dataclass(frozen=True)
class Fab:
    """Acción principal de la pantalla (por ejemplo "Agregar medicamento")."""

    label: str
    on_click: Callable
    icon_name: str = "plus-lg"


def layout_mode(page: ft.Page) -> str:
    width = page.width or DESKTOP_MIN_WIDTH
    if width < TABLET_MIN_WIDTH:
        return "mobile"
    if width < DESKTOP_MIN_WIDTH:
        return "tablet"
    return "desktop"


def _navigate(page: ft.Page, item: NavItem):
    getattr(page, item.go)()


def _bottom_bar(page: ft.Page, selected: str) -> ft.NavigationBar:
    c = colors()
    keys = [item.key for item in NAV_ITEMS]
    return ft.NavigationBar(
        destinations=[
            ft.NavigationBarDestination(
                label=item.label,
                icon=icon(item.icon_name, color=c.text_muted),
                selected_icon=icon(item.icon_selected, color=c.primary),
            )
            for item in NAV_ITEMS
        ],
        selected_index=keys.index(selected) if selected in keys else None,
        on_change=lambda e: _navigate(page, NAV_ITEMS[e.control.selected_index]),
        bgcolor=c.surface,
        indicator_color=c.primary_soft,
        height=72,
    )


def _rail(page: ft.Page, selected: str) -> ft.Container:
    c = colors()
    keys = [item.key for item in NAV_ITEMS]
    rail = ft.NavigationRail(
        destinations=[
            ft.NavigationRailDestination(
                label=item.label,
                icon=icon(item.icon_name, color=c.text_muted),
                selected_icon=icon(item.icon_selected, color=c.primary),
            )
            for item in NAV_ITEMS
        ],
        selected_index=keys.index(selected) if selected in keys else None,
        label_type=ft.NavigationRailLabelType.ALL,
        on_change=lambda e: _navigate(page, NAV_ITEMS[e.control.selected_index]),
        bgcolor=c.surface,
        indicator_color=c.primary_soft,
        min_width=88,
        group_alignment=-0.9,
    )
    return ft.Container(
        content=rail,
        border=ft.border.only(right=ft.BorderSide(1, c.border)),
    )


def _sidebar_item(page: ft.Page, item: NavItem, selected: bool) -> ft.Container:
    c = colors()
    color = c.primary if selected else c.text_muted
    return ft.Container(
        content=ft.Row(
            [icon(item.icon_selected if selected else item.icon_name, size=18, color=color),
             ui.text(item.label, color=c.primary if selected else c.text, strong=selected)],
            spacing=12,
        ),
        height=44,
        padding=ft.padding.symmetric(horizontal=12),
        border_radius=ui.RADIUS_CONTROL,
        bgcolor=c.primary_soft if selected else None,
        on_click=lambda e: _navigate(page, item),
        ink=True,
    )


def _sidebar(page: ft.Page, selected: str) -> ft.Container:
    c = colors()
    brand = ft.Row(
        [
            ft.Container(
                content=icon("heart-pulse", size=18, color=c.on_primary),
                width=36,
                height=36,
                border_radius=10,
                bgcolor=c.primary,
                alignment=ft.alignment.center,
            ),
            ft.Text("Health Tracker", size=18, font_family=FONT_HEADING, color=c.text),
        ],
        spacing=10,
    )
    return ft.Container(
        width=240,
        padding=ft.padding.symmetric(horizontal=16, vertical=24),
        bgcolor=c.surface,
        border=ft.border.only(right=ft.BorderSide(1, c.border)),
        content=ft.Column(
            [
                ft.Container(brand, padding=ft.padding.only(left=8, bottom=20)),
                *[_sidebar_item(page, item, item.key == selected) for item in NAV_ITEMS],
                ft.Container(expand=True),
                _sidebar_item(page, SETTINGS_ITEM, selected == SETTINGS_ITEM.key),
            ],
            spacing=6,
        ),
    )


def _header(page: ft.Page, title: str, subtitle: str | None, back: Callable | None, actions: list[ft.Control]) -> ft.Control:
    c = colors()
    title_block: list[ft.Control] = []
    if subtitle:
        title_block.append(ui.muted(subtitle, size=14))
    title_block.append(ui.heading(title, size=24 if back else 28))

    left: list[ft.Control] = []
    if back:
        left.append(ui.icon_button("chevron-left", lambda e: back(), "Volver", color=c.text))
    left.append(ft.Column(title_block, spacing=2, tight=True))

    return ft.Row(
        [ft.Row(left, spacing=4, expand=True), ft.Row(actions, spacing=10, wrap=True)],
        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )


def app_view(
    page: ft.Page,
    route: str,
    *,
    selected: str,
    title: str,
    body: list[ft.Control],
    subtitle: str | None = None,
    fab: Fab | None = None,
    back: Callable | None = None,
    actions: list[ft.Control] | None = None,
    bottom_bar: ft.Control | None = None,
) -> ft.View:
    """Arma una pantalla completa con la navegación que corresponde al ancho.

    ``back``: pantallas de detalle o formulario; en el celular ocultan la
    barra inferior y muestran una flecha para volver.
    ``bottom_bar``: botones fijos abajo (por ejemplo Cancelar / Guardar).
    """

    c = colors()
    mode = layout_mode(page)
    actions = list(actions or [])

    # En pantallas grandes la acción principal va arriba, como botón.
    if fab and mode != "mobile":
        actions.append(ui.button(fab.label, lambda e: fab.on_click(), icon_name=fab.icon_name))

    padding = 20 if mode == "mobile" else 32
    scroll_area = ft.Column(
        [_header(page, title, subtitle, back, actions), *body],
        spacing=18,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )
    content: list[ft.Control] = [ft.Container(scroll_area, padding=padding, expand=True)]
    if bottom_bar is not None:
        content.append(
            ft.Container(
                bottom_bar,
                padding=ft.padding.symmetric(horizontal=padding, vertical=12),
                bgcolor=c.surface,
                border=ft.border.only(top=ft.BorderSide(1, c.border)),
            )
        )
    main = ft.Column(content, spacing=0, expand=True)

    view = ft.View(route=route, padding=0, bgcolor=c.background, spacing=0)
    if mode == "mobile":
        view.controls = [main]
        if not back:
            view.navigation_bar = _bottom_bar(page, selected)
        if fab:
            view.floating_action_button = ft.FloatingActionButton(
                content=icon(fab.icon_name, size=22, color=c.on_primary),
                tooltip=fab.label,
                bgcolor=c.accent,
                shape=ft.RoundedRectangleBorder(radius=16),
                on_click=lambda e: fab.on_click(),
            )
    else:
        side = _rail(page, selected) if mode == "tablet" else _sidebar(page, selected)
        view.controls = [ft.Row([side, main], spacing=0, expand=True, vertical_alignment=ft.CrossAxisAlignment.STRETCH)]
    return view


def form_width() -> dict:
    """Columnas de ResponsiveRow para que un formulario no sea demasiado ancho."""
    return {"xs": 12, "md": 10, "lg": 8, "xl": 6}
