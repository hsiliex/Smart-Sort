import flet as ft
from pathlib import Path
import random
from datetime import datetime

from navegacion import crear_navegacion
from paleta_colores import *
from graficas import crear_grafica, crear_grafica_actividad
from tablas import crear_tabla, agregar_registro
from vistas import crear_vista_control, crear_vista_eventos


MAX_PUNTOS_ACTIVIDAD = 30


def main(page: ft.Page):
    page.title = "Smart-Sort - Panel de Supervisión"
    page.window.width = 1200
    page.window.height = 720
    page.window.min_width = 900
    page.window.min_height = 600

    page.window.icon = str(Path("assets/icon.ico"))

    page.bgcolor = COLOR_FONDO
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 0

    estado = {
        "activo": False,
        "velocidad": 50,
        "rojo": 0,
        "verde": 0,
        "azul": 0,
        "otros": 0,
        "total": 0,
    }

    historial = [(0, 0, 0, 0)]

    eventos = []

    def registrar_evento(mensaje):
        hora = datetime.now().strftime("%H:%M:%S")
        eventos.insert(0, f"[{hora}] {mensaje}")

        if len(eventos) > 20:
            eventos.pop()

        lista_eventos.controls = [
            ft.Text(evento, color=COLOR_TEXTO_SECUNDARIO)
            for evento in eventos
        ]

        page.update()

    def reiniciar_contadores(e):
        estado["rojo"] = 0
        estado["verde"] = 0
        estado["azul"] = 0
        estado["otros"] = 0
        estado["total"] = 0

        historial.clear()
        historial.append((0, 0, 0, 0))

        actualizar_tarjetas()
        actualizar_grafica()
        actualizar_grafica_actividad()

        tabla.controls.clear()

        registrar_evento("Contadores reiniciados")

        page.update()

    def cambiar_velocidad(e):
        estado["velocidad"] = int(e.control.value)
        texto_velocidad.value = f"Velocidad: {estado['velocidad']}%"

        page.update()

    def simular_objeto(e):
        if not estado["activo"]:
            registrar_evento("Sistema detenido")
            return

        color = random.choice(["rojo", "verde", "azul", "otros"])

        estado[color] += 1
        estado["total"] += 1

        historial.append((
            estado["rojo"],
            estado["verde"],
            estado["azul"],
            estado["otros"],
        ))

        if len(historial) > MAX_PUNTOS_ACTIVIDAD:
            historial.pop(0)

        hora = datetime.now().strftime("%H:%M:%S")

        agregar_registro(
            tabla,
            estado["total"],
            color.capitalize(),
            color.capitalize(),
            hora,
        )

        actualizar_tarjetas()
        actualizar_grafica()
        actualizar_grafica_actividad()

        registrar_evento(f"Objeto clasificado: {color}")

        page.update()

    def cambiar_estado(e):
        estado["activo"] = not estado["activo"]

        if estado["activo"]:
            boton_inicio.text = "Detener sistema"
            boton_inicio.icon = ft.Icons.STOP
            registrar_evento("Sistema iniciado")
        else:
            boton_inicio.text = "Iniciar sistema"
            boton_inicio.icon = ft.Icons.PLAY_ARROW
            registrar_evento("Sistema detenido")

        page.update()

    def crear_tarjeta(titulo, valor, color_icono, icono):
        return ft.Container(
            expand=True,
            padding=15,
            bgcolor=COLOR_PANEL,
            border_radius=12,
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Icon(icono, color=color_icono, size=28),
                            ft.Text(
                                titulo,
                                color=COLOR_TEXTO_SECUNDARIO,
                                size=14,
                            ),
                        ],
                    ),
                    ft.Text(
                        str(valor),
                        color=COLOR_TEXTO_PRINCIPAL,
                        size=26,
                        weight=ft.FontWeight.BOLD,
                    ),
                ],
            ),
        )

    tarjeta_total = crear_tarjeta(
        "Total de objetos",
        0,
        COLOR_AZUL,
        ft.Icons.INVENTORY,
    )

    tarjeta_rojo = crear_tarjeta(
        "Objetos rojos",
        0,
        COLOR_ROJO,
        ft.Icons.CIRCLE,
    )

    tarjeta_verde = crear_tarjeta(
        "Objetos verdes",
        0,
        COLOR_VERDE,
        ft.Icons.CIRCLE,
    )

    tarjeta_azul = crear_tarjeta(
        "Objetos azules",
        0,
        COLOR_AZUL,
        ft.Icons.CIRCLE,
    )

    def actualizar_tarjetas():
        tarjeta_total.content.controls[1].value = str(estado["total"])
        tarjeta_rojo.content.controls[1].value = str(estado["rojo"])
        tarjeta_verde.content.controls[1].value = str(estado["verde"])
        tarjeta_azul.content.controls[1].value = str(estado["azul"])

        page.update()

    def actualizar_grafica():
        grafica.content = crear_grafica(
            estado["rojo"],
            estado["verde"],
            estado["azul"],
            estado["otros"],
        )

        page.update()

    def actualizar_grafica_actividad():
        grafica_actividad.content = crear_grafica_actividad(historial)

        page.update()

    texto_velocidad = ft.Text(
        "Velocidad: 50%",
        color=COLOR_TEXTO_PRINCIPAL,
    )

    slider_velocidad = ft.Slider(
        min=0,
        max=100,
        value=50,
        divisions=10,
        on_change=cambiar_velocidad,
        active_color=COLOR_AZUL,
    )

    dropdown_modo = ft.Dropdown(
        label="Modo de clasificación",
        options=[
            ft.dropdown.Option("Automático"),
            ft.dropdown.Option("Manual"),
        ],
        value="Automático",
        width=250,
    )

    grafica_actividad = ft.Container(
        content=crear_grafica_actividad(historial),
        bgcolor=COLOR_PANEL,
        padding=15,
        border_radius=12,
        expand=True,
    )

    grafica = ft.Container(
        content=crear_grafica(
            estado["rojo"],
            estado["verde"],
            estado["azul"],
            estado["otros"],
        ),
        bgcolor=COLOR_PANEL,
        padding=15,
        border_radius=12,
        expand=True,
    )

    tabla = crear_tabla()

    lista_eventos = ft.Column(
        controls=[],
        spacing=8,
        scroll=ft.ScrollMode.AUTO,
    )

    boton_inicio = ft.ElevatedButton(
        "Iniciar sistema",
        icon=ft.Icons.PLAY_ARROW,
        on_click=cambiar_estado,
    )

    boton_reiniciar = ft.ElevatedButton(
        "Reiniciar contadores",
        icon=ft.Icons.REFRESH,
        on_click=reiniciar_contadores,
    )

    boton_simular = ft.ElevatedButton(
        "Simular objeto",
        icon=ft.Icons.ADD,
        on_click=simular_objeto,
    )

    vista_control = crear_vista_control(
        estado,
        boton_inicio,
        boton_reiniciar,
        texto_velocidad,
        slider_velocidad,
        dropdown_modo,
    )

    vista_eventos = crear_vista_eventos(lista_eventos)

    contenido = ft.Column(
        controls=[
            ft.Text(
                "Panel de supervisión",
                size=25,
                weight=ft.FontWeight.BOLD,
                color=COLOR_TEXTO_PRINCIPAL,
            ),

            ft.Row(
                controls=[
                    tarjeta_total,
                    tarjeta_rojo,
                    tarjeta_verde,
                    tarjeta_azul,
                ],
                spacing=15,
            ),

            ft.Row(
                controls=[
                    grafica_actividad,
                    grafica,
                ],
                spacing=15,
                expand=True,
            ),

            ft.Container(
                content=ft.Column(
                    controls=[
                        ft.Text(
                            "Registro de objetos",
                            size=18,
                            weight=ft.FontWeight.BOLD,
                            color=COLOR_TEXTO_PRINCIPAL,
                        ),
                        tabla,
                    ],
                ),
                bgcolor=COLOR_PANEL,
                padding=15,
                border_radius=12,
            ),
        ],
        expand=True,
        spacing=15,
        scroll=ft.ScrollMode.AUTO,
    )

    navegacion = crear_navegacion(
        vista_control,
        vista_eventos,
        contenido,
    )

    page.add(navegacion)


ft.run(main, assets_dir="assets")