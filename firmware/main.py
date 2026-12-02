import json
import time
import network
from umqtt.simple import MQTTClient

from config import (
    WIFI_SSID,
    WIFI_PASSWORD,
    MQTT_BROKER,
    MQTT_PORT,
    MQTT_CLIENT_ID,
    TOPIC_CMD,
    TOPIC_TELEMETRIA,
    TOPIC_STATUS,
)
from sensores import GestorSensores
from actuadores import Motor, Servo, IndicadoresLed


def conectar_wifi():
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if not wlan.isconnected():
        print("Conectando a Wi-Fi:", WIFI_SSID)
        wlan.connect(WIFI_SSID, WIFI_PASSWORD)
        intentos = 0
        while not wlan.isconnected() and intentos < 40:
            time.sleep_ms(250)
            intentos += 1
    if wlan.isconnected():
        print("Wi-Fi conectado. IP:", wlan.ifconfig()[0])
        return True
    print("No se pudo conectar a Wi-Fi.")
    return False


def esperar_ms(ms, cliente_mqtt):
    fin = time.ticks_add(time.ticks_ms(), ms)
    while time.ticks_diff(fin, time.ticks_ms()) > 0:
        if cliente_mqtt is not None:
            try:
                cliente_mqtt.check_msg()
            except OSError:
                pass
        time.sleep_ms(20)


def main():
    print("Iniciando firmware Smart-Sort...")
    sensor = GestorSensores()
    motor = Motor()
    servo = Servo()
    indicadores = IndicadoresLed()

    en_marcha = False
    modo_color = "Aleatorio"
    motor.detener()
    indicadores.sistema_detenido()

    client = None
    wifi_ok = conectar_wifi()

    def publicar(topico, payload_dict):
        if client is None:
            return
        try:
            client.publish(topico, json.dumps(payload_dict).encode("utf-8"))
        except OSError as err:
            print("Error publicando MQTT:", err)

    def aplicar_marcha(nuevo_estado, origen="mqtt"):
        nonlocal en_marcha
        en_marcha = bool(nuevo_estado)
        if en_marcha:
            motor.avanzar()
            indicadores.funcionamiento_normal()
            print("Sistema EN MARCHA (", origen, ")")
        else:
            motor.detener()
            indicadores.sistema_detenido()
            print("Sistema DETENIDO (", origen, ")")
        publicar(TOPIC_TELEMETRIA, {
            "tipo": "estado",
            "en_marcha": en_marcha,
            "origen": origen,
        })

    def al_recibir_mqtt(topic, msg):
        nonlocal modo_color
        try:
            data = json.loads(msg.decode("utf-8"))
        except Exception as err:
            print("Payload JSON inválido:", msg, err)
            return

        tipo = data.get("tipo")
        if tipo == "marcha":
            aplicar_marcha(data.get("en_marcha", False), origen="interfaz")
        elif tipo == "velocidad":
            vel = data.get("valor", 50)
            motor.establecer_velocidad(vel)
            print("Velocidad ajustada a:", vel, "%")
        elif tipo == "frecuencia":
            escala = data.get("escala")
            if escala:
                sensor.configurar_escala(escala)
                print("Escala TCS230 ajustada a:", escala)
        elif tipo == "modo":
            modo_color = data.get("valor", "Aleatorio")
            print("Modo de color:", modo_color)
        elif tipo == "reiniciar":
            aplicar_marcha(False, origen="reinicio_remoto")

    if wifi_ok:
        try:
            client = MQTTClient(
                client_id=MQTT_CLIENT_ID,
                server=MQTT_BROKER,
                port=MQTT_PORT,
                keepalive=60,
            )
            client.set_last_will(
                TOPIC_STATUS,
                json.dumps({"estado": "offline"}).encode("utf-8"),
                retain=True,
            )
            client.set_callback(al_recibir_mqtt)
            client.connect()
            client.subscribe(TOPIC_CMD)
            client.publish(
                TOPIC_STATUS,
                json.dumps({"estado": "online"}).encode("utf-8"),
                retain=True,
            )
            print("MQTT conectado y suscrito a:", TOPIC_CMD)
        except Exception as err:
            print("No se pudo conectar al bróker MQTT:", err)
            client = None

    ultimo_boton = False

    try:
        while True:
            if client is not None:
                try:
                    client.check_msg()
                except OSError:
                    pass

            # Botón físico con flanco ascendente para alternar marcha/paro
            presionado = sensor.esta_presionado()
            if presionado and not ultimo_boton:
                aplicar_marcha(not en_marcha, origen="boton_fisico")
                esperar_ms(250, client)
            ultimo_boton = presionado

            if en_marcha and sensor.hay_objeto():
                print("Objeto detectado. Deteniendo banda para lectura...")
                motor.detener()
                indicadores.sistema_detenido()
                esperar_ms(400, client)

                lectura_raw = sensor.leer_color_tcs230()
                color_raw = sensor.leer_color()

                if modo_color == "Solo Rojo":
                    color_final = "Rojo"
                elif modo_color == "Solo Verde":
                    color_final = "Verde"
                elif modo_color == "Solo Azul":
                    color_final = "Azul"
                else:
                    mapa_colores = {
                        "rojo": "Rojo",
                        "verde": "Verde",
                        "azul": "Azul",
                    }
                    color_final = mapa_colores.get(color_raw)

                if color_final == "Rojo":
                    servo.posicion_rojo()
                    publicar(TOPIC_TELEMETRIA, {
                        "tipo": "clasificacion",
                        "color": "Rojo",
                        "raw": lectura_raw,
                    })
                    esperar_ms(1000, client)
                elif color_final == "Verde":
                    servo.posicion_verde()
                    publicar(TOPIC_TELEMETRIA, {
                        "tipo": "clasificacion",
                        "color": "Verde",
                        "raw": lectura_raw,
                    })
                    esperar_ms(1000, client)
                elif color_final == "Azul":
                    servo.posicion_azul()
                    publicar(TOPIC_TELEMETRIA, {
                        "tipo": "clasificacion",
                        "color": "Azul",
                        "raw": lectura_raw,
                    })
                    esperar_ms(1000, client)
                else:
                    print("Color no reconocido:", lectura_raw)
                    publicar(TOPIC_TELEMETRIA, {
                        "tipo": "evento",
                        "mensaje": "Color no reconocido en sensor TCS230",
                    })

                if en_marcha:
                    motor.avanzar()
                    indicadores.funcionamiento_normal()
                esperar_ms(700, client)

            esperar_ms(80, client)

    except KeyboardInterrupt:
        print("Sistema detenido por usuario.")
        motor.detener()
        indicadores.sistema_detenido()
        if client is not None:
            try:
                client.publish(
                    TOPIC_STATUS,
                    json.dumps({"estado": "offline"}).encode("utf-8"),
                    retain=True,
                )
                client.disconnect()
            except Exception:
                pass


if __name__ == "__main__":
    main()