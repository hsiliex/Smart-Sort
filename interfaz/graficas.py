
import flet as ft
import flet_charts as fch

from paleta_colores import *
from estilos import borde_neon, brillo


def crear_barra_color(nombre, cantidad, color, porcentaje):
    return ft.Column(
        controls=[
            ft.Row(
                controls=[
                    ft.Text(
                        nombre,
                        color=COLOR_TEXTO_PRINCIPAL
                    ),
                    ft.Text(
                        f"{cantidad} objetos ({int(porcentaje * 100)}%)",
                        color=COLOR_TEXTO_SECUNDARIO
                    )
                ],
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN
            ),
            ft.ProgressBar(
                value=porcentaje,
                color=color,
                bgcolor=COLOR_FONDO_BARRA,
                height=10,
                border_radius=5
            )
        ],
        spacing=8
    )


def crear_grafica(rojos, verdes, azules):
    total = rojos + verdes + azules

    if total == 0:
        porcentaje_rojo = 0
        porcentaje_verde = 0
        porcentaje_azul = 0
    else:
        porcentaje_rojo = rojos / total
        porcentaje_verde = verdes / total
        porcentaje_azul = azules / total

    return ft.Container(
        bgcolor=COLOR_SUPERFICIE_PANEL,
        border=borde_neon(),
        shadow=brillo(),
        padding=20,
        border_radius=16,
        content=ft.Column(
            controls=[
                ft.Text(
                    "Clasificación de Objetos",
                    size=18,
                    weight=ft.FontWeight.BOLD,
                    color=COLOR_TEXTO_PRINCIPAL
                ),
                crear_barra_color(
                    "Rojo", rojos, COLOR_OBJETO_ROJO, porcentaje_rojo
                ),
                crear_barra_color(
                    "Verde", verdes, COLOR_OBJETO_VERDE, porcentaje_verde
                ),
                crear_barra_color(
                    "Azul", azules, COLOR_OBJETO_AZUL, porcentaje_azul
                )
            ],
            spacing=18
        )
    )


def crear_grafica_actividad(historial):

    # Evitar errores cuando todavía no existen registros
    if not historial:
        historial = [(0, 0, 0, 0)]

    # Obtener los últimos valores acumulados
    # historial: (n_objeto, rojos, verdes, azules)
    ultimo = historial[-1]

    rojos, verdes, azules = ultimo[1], ultimo[2], ultimo[3]
    total_actual = rojos + verdes + azules

    # Misma escala en las tres gráficas
    max_y = max(5, max(rojos, verdes, azules) + 2)

    min_x = historial[0][0]
    max_x = max(historial[-1][0], min_x + 1)

    def mini_grafica(nombre, indice, cantidad, color):

        serie = fch.LineChartData(
            points=[
                fch.LineChartDataPoint(fila[0], fila[indice])
                for fila in historial
            ],
            color=color,
            stroke_width=4,
            curved=False,
            rounded_stroke_cap=True,
            below_line_bgcolor=ft.Colors.with_opacity(0.22, color),
        )

        linea = ft.BorderSide(
            1,
            COLOR_GRILLA_GRAFICA
        )

        grafica = fch.LineChart(
            data_series=[serie],
            min_x=min_x,
            max_x=max_x,
            min_y=0,
            max_y=max_y,
            horizontal_grid_lines=fch.ChartGridLines(
                interval=max(1, max_y // 4),
                color=COLOR_GRILLA_GRAFICA,
                width=1,
                dash_pattern=[4, 4],
            ),
            border=ft.Border(
                bottom=linea,
                left=linea
            ),
            expand=True,
        )

        return ft.Container(
            expand=1,
            padding=16,
            border_radius=16,
            bgcolor=ft.Colors.with_opacity(0.08, color),
            border=ft.Border.all(
                1,
                ft.Colors.with_opacity(0.45, color)
            ),
            content=ft.Column(
                spacing=10,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Row(
                                spacing=8,
                                controls=[
                                    ft.Container(
                                        width=12,
                                        height=12,
                                        border_radius=6,
                                        bgcolor=color,
                                    ),
                                    ft.Text(
                                        nombre,
                                        size=16,
                                        weight=ft.FontWeight.BOLD,
                                        color="#FFFFFF",
                                    ),
                                ],
                            ),
                            ft.Text(
                                str(cantidad),
                                size=36,
                                weight=ft.FontWeight.BOLD,
                                color=color,
                            ),
                        ],
                    ),
                    ft.Container(
                        height=170,
                        content=grafica
                    ),
                ],
            ),
        )

    return ft.Container(
        bgcolor=COLOR_PANEL_GRAFICA,
        border=borde_neon(COLOR_NEON_MORADO),
        padding=24,
        border_radius=20,
        shadow=brillo(COLOR_NEON_MORADO, 0.25),
        content=ft.Column(
            spacing=18,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        ft.Column(
                            spacing=2,
                            controls=[
                                ft.Text(
                                    "Evolución por color",
                                    size=20,
                                    weight=ft.FontWeight.BOLD,
                                    color="#FFFFFF",
                                ),
                                ft.Text(
                                    "Cada objeto clasificado se suma al acumulado de su color",
                                    size=12,
                                    color=COLOR_TEXTO_GRAFICA,
                                ),
                            ],
                        ),
                        ft.Column(
                            spacing=0,
                            horizontal_alignment=ft.CrossAxisAlignment.END,
                            controls=[
                                ft.Text(
                                    str(total_actual),
                                    size=38,
                                    weight=ft.FontWeight.BOLD,
                                    color=COLOR_NEON_MORADO,
                                ),
                                ft.Text(
                                    "total",
                                    size=12,
                                    color=COLOR_TEXTO_GRAFICA,
                                ),
                            ],
                        ),
                    ],
                ),
                ft.Row(
                    spacing=16,
                    controls=[
                        mini_grafica(
                            "Rojo", 1, rojos, COLOR_NEON_ROJO
                        ),
                        mini_grafica(
                            "Verde", 2, verdes, COLOR_NEON_VERDE
                        ),
                        mini_grafica(
                            "Azul", 3, azules, COLOR_NEON_AZUL
                        ),
                    ],
                ),
            ],
        ),
    )
