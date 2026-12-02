import asyncio
import queue
from datetime import datetime
from pathlib import Path
import flet as ft

from cliente_mqtt import (
    ClienteSmartSort,
    TOPIC_STATUS,
    TOPIC_TELEMETRIA,
)
from estilos import borde_neon, brillo
from galeria import crear_galeria
from graficas import crear_grafica, crear_grafica_actividad
from navegacion import crear_navegacion
from paleta_colores import *
from tablas import agregar_registro, crear_tabla
from vistas import crear_vista_control, crear_vista_eventos


def escala_tcs230(porcentaje):
    if porcentaje <= 10:
        return "2%", "S0=L, S1=H"
    elif porcentaje <= 50:
        return "20%", "S0=H, S1=L"
    else:
        return "100%", "S0=H, S1=H"


def main(page: ft.Page):
    page.title = "Smart-Sort - Panel de Supervisión"
    page.window.width = 1200
    page.window.height = 720
    page.window.min_width = 900
    page.window.min_height = 600
    page.bgcolor = COLOR_FONDO_OSCURO
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 10
    ruta_icono = Path(__file__).parent / "assets" / "smart_sort.ico"
    if ruta_icono.exists():
        page.window.icon = str(ruta_icono)

    rojos = 0
    verdes = 0
    azules = 0
    total = 0
    sistema_en_marcha = False
    ultimo_color = "Ninguno"
    eventos_registrados = []
    MAX_PUNTOS_ACTIVIDAD = 30
    historial = [(0, 0, 0, 0)]
    cola_mqtt = queue.Queue()

    tabla = crear_tabla()

    val_estado_sistema = ft.Text(
        "Detenido",
        size=22,
        weight=ft.FontWeight.BOLD,
        color=COLOR_ROJO_PELIGRO,
    )

    estado_control = ft.Text(
        "Detenido",
        size=22,
        weight=ft.FontWeight.BOLD,
        color=COLOR_ROJO_PELIGRO,
    )

    valor_color = ft.Text(
        "Ninguno",
        size=22,
        weight=ft.FontWeight.BOLD,
        color=COLOR_TEXTO_SECUNDARIO,
    )

    valor_procesados = ft.Text(
        "0",
        size=26,
        weight=ft.FontWeight.BOLD,
        color=COLOR_TEXTO_PRINCIPAL,
    )

    val_mqtt = ft.Text(
        "Conectando...",
        size=20,
        weight=ft.FontWeight.BOLD,
        color=COLOR_NARANJA_ADVERTENCIA,
    )

    lista_eventos = ft.Column(
        spacing=8,
        scroll=ft.ScrollMode.AUTO,
    )

    def registrar_evento(mensaje):
        hora = datetime.now().strftime("%H:%M:%S")
        eventos_registrados.insert(0, f"[{hora}] {mensaje}")
        if len(eventos_registrados) > 20:
            eventos_registrados.pop()

        lista_eventos.controls.clear()
        for evento in eventos_registrados:
            lista_eventos.controls.append(
                ft.Text(
                    evento,
                    color=COLOR_TEXTO_PRINCIPAL,
                    size=13,
                )
            )

    def actualizar_apariencia_marcha():
        if sistema_en_marcha:
            texto_estado = "En Marcha"
            color_estado = COLOR_VERDE_EN_MARCHA
            texto_boton = "Detener sistema"
            icono_boton = ft.Icons.STOP
            color_boton = COLOR_ROJO_PELIGRO
            boton_simular.disabled = False
        else:
            texto_estado = "Detenido"
            color_estado = COLOR_ROJO_PELIGRO
            texto_boton = "Iniciar sistema"
            icono_boton = ft.Icons.PLAY_ARROW
            color_boton = COLOR_VERDE_EN_MARCHA
            boton_simular.disabled = True

        val_estado_sistema.value = texto_estado
        val_estado_sistema.color = color_estado
        estado_control.value = texto_estado
        estado_control.color = color_estado

        for btn in (boton_marcha, boton_marcha_control):
            if isinstance(btn.content, ft.Text):
                btn.content.value = texto_boton
            else:
                btn.content = texto_boton
            btn.icon = icono_boton
            btn.bgcolor = color_boton

    def registrar_clasificacion(color_detectado, raw_info=None):
        nonlocal rojos, verdes, azules, total, ultimo_color

        if color_detectado == "Rojo":
            rojos += 1
            valor_color.color = COLOR_OBJETO_ROJO
        elif color_detectado == "Verde":
            verdes += 1
            valor_color.color = COLOR_OBJETO_VERDE
        elif color_detectado == "Azul":
            azules += 1
            valor_color.color = COLOR_OBJETO_AZUL
        else:
            registrar_evento(f"Color no reconocido (raw={raw_info})")
            return

        total += 1
        historial.append((total, rojos, verdes, azules))
        del historial[:-MAX_PUNTOS_ACTIVIDAD]
        contenedor_actividad.content = crear_grafica_actividad(historial)

        ultimo_color = color_detectado
        valor_color.value = ultimo_color
        valor_procesados.value = str(total)
        contenedor_grafica.content = crear_grafica(rojos, verdes, azules)

        hora = datetime.now().strftime("%H:%M:%S")
        agregar_registro(tabla, total, color_detectado, hora)
        registrar_evento(f"Objeto {total} clasificado: {color_detectado}")

    def alternar_marcha(e):
        nonlocal sistema_en_marcha
        nuevo_estado = not sistema_en_marcha
        cliente_mqtt.publicar_comando({"tipo": "marcha", "en_marcha": nuevo_estado})
        if not cliente_mqtt.conectado:
            sistema_en_marcha = nuevo_estado
            actualizar_apariencia_marcha()
            registrar_evento(
                "Sistema iniciado (sin bróker)" if sistema_en_marcha else "Sistema detenido (sin bróker)"
            )
            page.update()

    def reiniciar_contadores(e):
        nonlocal rojos, verdes, azules, total, ultimo_color
        rojos = 0
        verdes = 0
        azules = 0
        total = 0
        ultimo_color = "Ninguno"

        valor_color.value = ultimo_color
        valor_color.color = COLOR_TEXTO_SECUNDARIO
        valor_procesados.value = "0"
        tabla.rows.clear()
        historial.clear()
        historial.append((0, 0, 0, 0))
        contenedor_actividad.content = crear_grafica_actividad(historial)
        contenedor_grafica.content = crear_grafica(rojos, verdes, azules)

        cliente_mqtt.publicar_comando({"tipo": "reiniciar"})
        registrar_evento("Contadores y tabla reiniciados; comando enviado al ESP32")
        page.update()

    def simular_objeto(e):
        if not sistema_en_marcha:
            registrar_evento("No se puede clasificar: sistema detenido")
            page.update()
            return

        modo = dropdown_modo.value
        color_detectado = (
            modo.replace("Solo ", "")
            if modo in ("Solo Rojo", "Solo Verde", "Solo Azul")
            else "Rojo"
        )
        registrar_clasificacion(color_detectado)
        page.update()

    def cambiar_velocidad(e):
        vel = int(slider_velocidad.value)
        texto_velocidad.value = f"Velocidad de banda: {vel}%"
        page.update()

    def confirmar_velocidad(e):
        vel = int(slider_velocidad.value)
        cliente_mqtt.publicar_comando({"tipo": "velocidad", "valor": vel})
        registrar_evento(f"Velocidad enviada al ESP32: {vel}%")
        page.update()

    def cambiar_frecuencia(e):
        valor = int(slider_frecuencia.value)
        escala, pines = escala_tcs230(valor)
        texto_frecuencia.value = (
            f"Frecuencia: {valor}%  →  escala {escala} ({pines})"
        )
        page.update()

    def confirmar_frecuencia(e):
        valor = int(slider_frecuencia.value)
        escala, _ = escala_tcs230(valor)
        cliente_mqtt.publicar_comando({"tipo": "frecuencia", "escala": escala})
        registrar_evento(
            f"Escala TCS230 enviada al ESP32: {escala} ({valor}%)"
        )
        page.update()

    def cambiar_modo_color(e):
        modo = dropdown_modo.value
        cliente_mqtt.publicar_comando({"tipo": "modo", "valor": modo})
        registrar_evento(f"Modo de color enviado al ESP32: {modo}")
        page.update()

    def aplicar_mensaje_mqtt(topico, datos):
        print("MQTT recibido:", topico, datos)
        nonlocal sistema_en_marcha

        if topico == "__conexion__":
            if datos.get("conectado"):
                val_mqtt.value = "Conectado"
                val_mqtt.color = COLOR_VERDE_EN_MARCHA
                registrar_evento("Interfaz conectada a broker.emqx.io")
            else:
                val_mqtt.value = "Desconectado"
                val_mqtt.color = COLOR_ROJO_PELIGRO
                registrar_evento("Interfaz desconectada del bróker MQTT")
            return

        if topico == TOPIC_STATUS:
            estado_nodo = datos.get("estado", "desconocido")
            val_mqtt.value = f"ESP32: {estado_nodo.capitalize()}"
            val_mqtt.color = (
                COLOR_VERDE_EN_MARCHA if estado_nodo == "online" else COLOR_ROJO_PELIGRO
            )
            registrar_evento(f"Estado del ESP32: {estado_nodo}")
            return

        if topico == TOPIC_TELEMETRIA:
            tipo = datos.get("tipo")
            if tipo == "estado":
                sistema_en_marcha = bool(datos.get("en_marcha", False))
                actualizar_apariencia_marcha()
                origen = datos.get("origen", "esp32")
                registrar_evento(
                    f"Estado confirmado ({origen}): {'En Marcha' if sistema_en_marcha else 'Detenido'}"
                )
            elif tipo == "clasificacion":
                registrar_clasificacion(
                    datos.get("color"),
                    raw_info=datos.get("raw"),
                )
            elif tipo == "evento":
                registrar_evento(datos.get("mensaje", "Evento de telemetría"))

    async def consumir_cola_mqtt():
        while True:
            hubo_cambios = False
            while not cola_mqtt.empty():
                topico, datos = cola_mqtt.get_nowait()
                aplicar_mensaje_mqtt(topico, datos)
                hubo_cambios = True
            if hubo_cambios:
                page.update()
            await asyncio.sleep(0.1)

    def encolar_mensaje_mqtt(topico, datos):
        cola_mqtt.put((topico, datos))

    def crear_kpi(titulo_kpi, valor_ctrl, icono, color_icono):
        return ft.Container(
            expand=1,
            bgcolor=ft.Colors.with_opacity(0.10, color_icono),
            border=borde_neon(color_icono),
            shadow=brillo(color_icono, 0.25),
            padding=20,
            border_radius=16,
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Column(
                        spacing=5,
                        controls=[
                            ft.Text(
                                titulo_kpi,
                                color=COLOR_TEXTO_SECUNDARIO,
                                size=12,
                            ),
                            valor_ctrl,
                        ],
                    ),
                    ft.Icon(
                        icono,
                        color=color_icono,
                        size=32,
                    ),
                ],
            ),
        )

    tarjetas_kpi = ft.Row(
        spacing=15,
        controls=[
            crear_kpi(
                "ESTADO SISTEMA",
                val_estado_sistema,
                ft.Icons.POWER_SETTINGS_NEW,
                COLOR_VERDE_EN_MARCHA,
            ),
            crear_kpi(
                "ÚLTIMO COLOR",
                valor_color,
                ft.Icons.PALETTE,
                COLOR_OBJETO_ROJO,
            ),
            crear_kpi(
                "TOTAL PROCESADOS",
                valor_procesados,
                ft.Icons.FACTORY,
                COLOR_NARANJA_ADVERTENCIA,
            ),
            crear_kpi(
                "ESTADO MQTT",
                val_mqtt,
                ft.Icons.WIFI,
                COLOR_AZUL_PRINCIPAL,
            ),
        ],
    )

    boton_marcha = ft.FilledButton(
        "Iniciar sistema",
        icon=ft.Icons.PLAY_ARROW,
        bgcolor=COLOR_VERDE_EN_MARCHA,
        color=COLOR_TEXTO_SOBRE_BOTON,
        on_click=alternar_marcha,
    )

    boton_marcha_control = ft.FilledButton(
        "Iniciar sistema",
        icon=ft.Icons.PLAY_ARROW,
        bgcolor=COLOR_VERDE_EN_MARCHA,
        color=COLOR_TEXTO_SOBRE_BOTON,
        on_click=alternar_marcha,
    )

    boton_simular = ft.FilledButton(
        "Simular objeto",
        icon=ft.Icons.ADD,
        bgcolor=COLOR_AZUL_PRINCIPAL,
        color=COLOR_TEXTO_SOBRE_BOTON,
        on_click=simular_objeto,
        disabled=True,
    )

    boton_reiniciar = ft.FilledButton(
        "Reiniciar conteo",
        icon=ft.Icons.RESTART_ALT,
        bgcolor=COLOR_NARANJA_ADVERTENCIA,
        color=COLOR_TEXTO_SOBRE_BOTON,
        on_click=reiniciar_contadores,
    )

    texto_velocidad = ft.Text(
        "Velocidad de banda: 50%",
        color=COLOR_TEXTO_PRINCIPAL,
    )

    slider_velocidad = ft.Slider(
        min=0,
        max=100,
        divisions=10,
        value=50,
        label="{value}%",
        active_color=COLOR_NEON_AZUL,
        inactive_color=COLOR_FONDO_BARRA,
        on_change=cambiar_velocidad,
        on_change_end=confirmar_velocidad,
    )

    dropdown_modo = ft.Dropdown(
        value="Aleatorio",
        border_color=COLOR_BORDE_NEON,
        on_select=cambiar_modo_color,
        options=[
            ft.dropdown.Option("Aleatorio"),
            ft.dropdown.Option("Solo Rojo"),
            ft.dropdown.Option("Solo Verde"),
            ft.dropdown.Option("Solo Azul"),
        ],
    )

    texto_frecuencia = ft.Text(
        "Frecuencia: 20%  →  escala 20% (S0=H, S1=L)",
        color=COLOR_TEXTO_PRINCIPAL,
    )

    slider_frecuencia = ft.Slider(
        min=2,
        max=100,
        divisions=49,
        value=20,
        label="{value}%",
        active_color=COLOR_NEON_AZUL,
        inactive_color=COLOR_FONDO_BARRA,
        on_change=cambiar_frecuencia,
        on_change_end=confirmar_frecuencia,
    )

    contenedor_grafica = ft.Container(
        content=crear_grafica(rojos, verdes, azules)
    )

    contenedor_actividad = ft.Container(
        content=crear_grafica_actividad(historial)
    )

    contenedor_galeria = ft.Container(
        content=crear_galeria()
    )

    contenedor_tabla = ft.Container(
        bgcolor=COLOR_SUPERFICIE_PANEL,
        border=borde_neon(),
        shadow=brillo(),
        padding=15,
        border_radius=15,
        content=ft.Column(
            controls=[
                ft.Text(
                    "Últimos registros",
                    size=18,
                    weight=ft.FontWeight.BOLD,
                    color=COLOR_TEXTO_PRINCIPAL,
                ),
                tabla,
            ],
            spacing=10,
        ),
    )

    dashboard = ft.Column(
        expand=True,
        spacing=20,
        scroll=ft.ScrollMode.AUTO,
        controls=[
            ft.Column(
                spacing=3,
                controls=[
                    ft.Text(
                        "Dashboard",
                        size=30,
                        weight=ft.FontWeight.BOLD,
                        color=COLOR_TEXTO_PRINCIPAL,
                    ),
                    ft.Text(
                        "Supervisión general del proceso - Smart-Sort",
                        size=13,
                        color=COLOR_TEXTO_SECUNDARIO,
                    ),
                ],
            ),
            tarjetas_kpi,
            ft.Row(
                controls=[
                    boton_marcha,
                    boton_simular,
                ],
                spacing=10,
                wrap=True,
            ),
            contenedor_actividad,
            contenedor_grafica,
            contenedor_galeria,
            contenedor_tabla,
        ],
    )

    vista_control = crear_vista_control(
        estado_control,
        boton_marcha_control,
        boton_reiniciar,
        texto_velocidad,
        slider_velocidad,
        dropdown_modo,
        texto_frecuencia,
        slider_frecuencia,
    )

    vista_eventos = crear_vista_eventos(lista_eventos)

    area_principal = ft.Container(
        expand=True,
        padding=30,
        content=dashboard,
    )

    def cambiar_seccion(e):
        indice = e.control.selected_index

        if indice == 0:
            area_principal.content = dashboard
        elif indice == 1:
            area_principal.content = vista_control
        elif indice == 2:
            area_principal.content = vista_eventos

        page.update()

    barra_lateral = ft.Container(
        width=230,
        bgcolor=COLOR_SUPERFICIE_PANEL,
        border=borde_neon(),
        shadow=brillo(),
        padding=10,
        border_radius=15,
        content=crear_navegacion(cambiar_seccion),
    )

    estructura = ft.Row(
        expand=True,
        spacing=0,
        controls=[
            barra_lateral,
            area_principal,
        ],
    )

    cliente_mqtt = ClienteSmartSort(on_mensaje=encolar_mensaje_mqtt)
    page.on_disconnect = lambda e: cliente_mqtt.desconectar()

    page.add(estructura)
    cliente_mqtt.conectar()
    page.run_task(consumir_cola_mqtt)

    registrar_evento("Interfaz iniciada con enlace MQTT")
    page.update()


ft.run(main, assets_dir="assets")
