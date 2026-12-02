import json
import paho.mqtt.client as mqtt

BROKER = "broker.emqx.io"
PORT = 1883
TOPIC_CMD = "smartsort/ana_sofi/cmd"
TOPIC_TELEMETRIA = "smartsort/ana_sofi/telemetria"
TOPIC_STATUS = "smartsort/ana_sofi/status"


class ClienteSmartSort:
    def __init__(self, on_mensaje=None):
        self.on_mensaje = on_mensaje
        self.ultimo_estado = {}
        self.ultima_telemetria = {}
        self.conectado = False
        self.client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
        self.client.on_connect = self._al_conectar
        self.client.on_disconnect = self._al_desconectar
        self.client.on_message = self._al_recibir

    def conectar(self):
        try:
            self.client.connect(BROKER, PORT, keepalive=60)
            self.client.loop_start()
        except Exception as err:
            self.conectado = False
            print("Error al conectar a MQTT:", err)
            if self.on_mensaje:
                self.on_mensaje("__conexion__", {"conectado": False, "error": str(err)})

    def desconectar(self):
        self.client.loop_stop()
        self.client.disconnect()

    def publicar_comando(self, payload: dict):
        self.client.publish(TOPIC_CMD, json.dumps(payload), qos=0)

    def _al_conectar(self, client, userdata, flags, reason_code, properties):
        codigo_val = getattr(reason_code, "value", reason_code)
        self.conectado = codigo_val == 0 or str(reason_code).lower() == "success"
        print("MQTT on_connect reason_code:", reason_code)
        if self.conectado:
            client.subscribe([(TOPIC_TELEMETRIA, 0), (TOPIC_STATUS, 0)])
        if self.on_mensaje:
            self.on_mensaje(
                "__conexion__",
                {
                    "conectado": self.conectado,
                    "codigo": codigo_val,
                    "detalle": str(reason_code),
                },
            )

    def _al_desconectar(self, client, userdata, disconnect_flags, reason_code, properties):
        self.conectado = False
        if self.on_mensaje:
            self.on_mensaje(
                "__conexion__",
                {"conectado": False, "detalle": str(reason_code)},
            )

    def _al_recibir(self, client, userdata, msg):
        try:
            datos = json.loads(msg.payload.decode("utf-8"))
        except Exception:
            datos = {"raw": msg.payload.decode("utf-8", errors="replace")}

        if msg.topic == TOPIC_STATUS:
            self.ultimo_estado = datos
        elif msg.topic == TOPIC_TELEMETRIA:
            self.ultima_telemetria = datos

        if self.on_mensaje:
            self.on_mensaje(msg.topic, datos)