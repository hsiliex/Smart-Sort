
import flet as ft
from pathlib import Path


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
                    border_radius=10,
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
            alignment=ft.Alignment.CENTER,
            content=ft.Column(
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Icon(
                        ft.Icons.IMAGE_OUTLINED,
                        size=40,
                    ),
                    ft.Text("Aún no hay imágenes del prototipo"),
                    ft.Text(
                        "Agrega fotografías en la carpeta assets/prototipo"
                    ),
                ],
            ),
        )

    return ft.Container(
        padding=20,
        border_radius=16,
        content=ft.Column(
            spacing=14,
            controls=[
                ft.Text(
                    "Imágenes del prototipo",
                    size=18,
                    weight=ft.FontWeight.BOLD,
                ),
                contenido,
            ],
        ),
    )
