
import flet as ft
from pathlib import Path

from paleta_colores import *
from estilos import borde_neon, brillo


EXTENSIONES = {".png", ".jpg", ".jpeg", ".webp", ".gif"}
CARPETA = Path(__file__).parent / "assets" / "prototipo"


def crear_galeria():
    CARPETA.mkdir(parents=True, exist_ok=True)

    imagenes = sorted(
        f for f in CARPETA.iterdir()
        if f.suffix.lower() in EXTENSIONES
    )

    if imagenes:
        contenido = ft.Row(
            wrap=True,
            spacing=15,
            run_spacing=15,
            controls=[
                ft.Container(
                    width=280,
                    height=200,
                    border_radius=14,
                    border=borde_neon(COLOR_NEON_AZUL),
                    shadow=brillo(COLOR_NEON_AZUL),
                    clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                    content=ft.Image(
                        src=f"prototipo/{f.name}",
                        fit=ft.BoxFit.COVER,
                    ),
                )
                for f in imagenes
            ],
        )
    else:
        contenido = ft.Container(
            height=160,
            border_radius=14,
            bgcolor=COLOR_FONDO_BARRA,
            border=borde_neon(),
            alignment=ft.Alignment.CENTER,
            content=ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=6,
                controls=[
                    ft.Icon(
                        ft.Icons.ADD_PHOTO_ALTERNATE,
                        size=40,
                        color=COLOR_TEXTO_SECUNDARIO,
                    ),
                    ft.Text(
                        "Aún no hay imágenes del prototipo",
                        color=COLOR_TEXTO_PRINCIPAL,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        "Copia tus fotos en interfaz/assets/prototipo/ y reinicia la app",
                        size=12,
                        color=COLOR_TEXTO_SECUNDARIO,
                    ),
                ],
            ),
        )

    return ft.Container(
        bgcolor=COLOR_SUPERFICIE_PANEL,
        padding=20,
        border_radius=16,
        border=borde_neon(),
        shadow=brillo(),
        content=ft.Column(
            spacing=14,
            controls=[
                ft.Text(
                    "Imágenes del prototipo",
                    size=18,
                    weight=ft.FontWeight.BOLD,
                    color=COLOR_TEXTO_PRINCIPAL,
                ),
                contenido,
            ],
        ),
    )

