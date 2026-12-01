
import flet as ft
from paleta_colores import *


def crear_encabezado():
    return ft.Container(
        padding=ft.Padding.only(top=10, bottom=20, left=10, right=10),
        content=ft.Column(
            spacing=10,
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Container(
                    width=64,
                    height=64,
                    border_radius=18,
                    alignment=ft.Alignment.CENTER,
                    gradient=ft.LinearGradient(
                        begin=ft.Alignment.TOP_LEFT,
                        end=ft.Alignment.BOTTOM_RIGHT,
                        colors=[COLOR_AZUL_PRINCIPAL, COLOR_ACENTO_MORADO],
                    ),
                    content=ft.Icon(
                        ft.Icons.PRECISION_MANUFACTURING,
                        size=34,
                        color=COLOR_TEXTO_SOBRE_BOTON,
                    ),
                ),
                ft.Text(
                    "Smart-Sort",
                    size=22,
                    weight=ft.FontWeight.BOLD,
                    color=COLOR_TEXTO_PRINCIPAL,
                ),
                ft.Text(
                    "Panel de Supervisión",
                    size=12,
                    color=COLOR_TEXTO_SECUNDARIO,
                ),
                ft.Divider(height=10, color=COLOR_FONDO_BARRA),
            ],
        ),
    )


def crear_navegacion(cambiar_seccion, logo=None):
    return ft.NavigationRail(
        selected_index=0,
        extended=True,
        min_extended_width=210,
        bgcolor=COLOR_SUPERFICIE_PANEL,
        leading=crear_encabezado(),
        on_change=cambiar_seccion,
        destinations=[
            ft.NavigationRailDestination(
                icon=ft.Icons.DASHBOARD_OUTLINED,
                selected_icon=ft.Icons.DASHBOARD,
                label="Dashboard",
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.TUNE,
                label="Control y Motor",
            ),
            ft.NavigationRailDestination(
                icon=ft.Icons.LIST_ALT,
                label="Eventos y Alertas",
            ),
        ],
    )

