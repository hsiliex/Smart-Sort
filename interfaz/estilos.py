import flet as ft
from paleta_colores import *


def borde_neon(color=COLOR_BORDE_NEON, ancho=1):
    return ft.Border.all(ancho, ft.Colors.with_opacity(0.8, color))


def brillo(color=COLOR_BORDE_NEON, intensidad=0.30):
    return ft.BoxShadow(
        blur_radius=18,
        color=ft.Colors.with_opacity(intensidad, color),
        offset=ft.Offset(0, 0),
    )
