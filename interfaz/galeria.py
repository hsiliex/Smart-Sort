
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
        if f.is_file() and f.suffix.lower() in EXTENSIONES
    )

    if imagenes:
        contenido = ft.Row(
            wrap=True,
            spacing=15,
            run_spacing=15,
            controls=[
                ft.Container(
                    width=280,
                    border_radius=14,
                    border=borde_neon(COLOR_NEON_AZUL),
                    shadow=brillo(COLOR_NEON_AZUL),
                    clip_behavior=ft.ClipBehavior.ANTI_ALIAS,
                    bgcolor=COLOR_FONDO_BARRA,
                    content=ft.Column(
                        spacing=8,
                        controls=[
                            ft.Container(
                                height=180,
                                content=ft.Image(
                                    src=f"prototipo/{f.name}",
                                    width=280,
                                    height=180,
                                    fit=ft.BoxFit.COVER,
                                ),
                            ),
                            ft.Container(
                                padding=10,
                                content=ft.Text(
                                    f.stem.replace("_", " ").capitalize(),
                                    color=COLOR_TEXTO_PRINCIPAL,
                                    weight=ft.FontWeight.BOLD,
                                    text_align=ft.TextAlign.CENTER,
                                ),
                            ),
                        ],
                    ),
                )
                for f in imagenes
            ],
        )

        mensaje = ft.Text(
            f"Se encontraron {len(imagenes)} imágenes del prototipo",
            size=13,
            color=COLOR_TEXTO_SECUNDARIO,
        )

    else:
        contenido = ft.Container(
            height=180,
            border_radius=14,
            bgcolor=COLOR_FONDO_BARRA,
            border=borde_neon(),
            alignment=ft.Alignment.CENTER,
            content=ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                spacing=8,
                controls=[
                    ft.Icon(
                        ft.Icons.ADD_PHOTO_ALTERNATE,
                        size=45,
                        color=COLOR_NEON_AZUL,
                    ),
                    ft.Text(
                        "Aún no hay imágenes del prototipo",
                        color=COLOR_TEXTO_PRINCIPAL,
                        weight=ft.FontWeight.BOLD,
                    ),
                    ft.Text(
                        "Agrega fotografías en la carpeta assets/prototipo/",
                        size=12,
                        color=COLOR_TEXTO_SECUNDARIO,
                        text_align=ft.TextAlign.CENTER,
                    ),
                ],
            ),
        )

        mensaje = ft.Text(
            "Galería vacía",
            size=13,
            color=COLOR_TEXTO_SECUNDARIO,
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
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Text(
                            "Imágenes del prototipo",
                            size=18,
                            weight=ft.FontWeight.BOLD,
                            color=COLOR_TEXTO_PRINCIPAL,
                        ),
                        ft.Icon(
                            ft.Icons.PHOTO_LIBRARY,
                            color=COLOR_NEON_AZUL,
                            size=24,
                        ),
                    ],
                ),
                mensaje,
                contenido,
            ],
        ),
    )

