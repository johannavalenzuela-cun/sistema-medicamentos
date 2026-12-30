"""Íconos de Bootstrap Icons (https://icons.getbootstrap.com, licencia MIT).

La fuente está en assets/fonts/bootstrap-icons.ttf. Cada ícono es un carácter
de esa fuente; aquí se guarda el código de los que usa la app.
Para agregar uno: buscar su código en bootstrap-icons.json de la versión 1.11.3.
"""

import flet as ft

ICON_FONT = "bootstrap-icons"

CODES = {
    "house": 0xF425,
    "house-fill": 0xF424,
    "capsule": 0xF7DF,
    "capsule-pill": 0xF7DE,
    "calendar3": 0xF214,
    "calendar3-fill": 0xF20F,
    "calendar-event": 0xF1E8,
    "calendar-plus": 0xF1EF,
    "bar-chart-line": 0xF17C,
    "bar-chart-line-fill": 0xF17B,
    "person": 0xF4E1,
    "person-fill": 0xF4DA,
    "gear": 0xF3E5,
    "gear-fill": 0xF3E2,
    "plus-lg": 0xF64D,
    "bell": 0xF18A,
    "chevron-right": 0xF285,
    "chevron-left": 0xF284,
    "trash3": 0xF78B,
    "pencil": 0xF4CB,
    "x-lg": 0xF659,
    "check-lg": 0xF633,
    "check-circle-fill": 0xF26A,
    "clock": 0xF293,
    "geo-alt": 0xF3E8,
    "moon-stars": 0xF496,
    "sun": 0xF5A2,
    "arrow-counterclockwise": 0xF117,
    "exclamation-circle": 0xF333,
    "wifi-off": 0xF61B,
    "heart-pulse": 0xF76F,
    "journal-text": 0xF444,
    "inbox": 0xF42D,
    "box-arrow-in-right": 0xF1BE,
    "box-arrow-right": 0xF1C3,
    "person-plus": 0xF4DD,
    "arrow-right": 0xF138,
}


def icon(name: str, size: float = 20, color: str | None = None) -> ft.Text:
    """Devuelve el ícono ``name`` como un control de Flet."""

    return ft.Text(
        chr(CODES[name]),
        font_family=ICON_FONT,
        size=size,
        color=color,
        text_align=ft.TextAlign.CENTER,
    )
