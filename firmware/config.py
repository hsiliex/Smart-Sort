
# ==========================================
# CONFIGURACION DE PINES - SMART SORT
# ==========================================

# LEDs indicadores
led_verde = 22
led_rojo = 23

# Boton de inicio
Pin_boton = 15

# Sensor infrarrojo TCRT5000
Pin_IR = 4

# Sensor de color TCS230
Pin_S0 = 16
Pin_S1 = 17
Pin_S2 = 5
Pin_S3 = 18
Pin_OUT = 19

# Driver L298N
Pin_IN1 = 25
Pin_IN2 = 26
Pin_ENA = 14
# Servomotor
Pin_servo = 13

# Configuración WIFI y MQTT

WIFI_SSID = "iPhone de Sofa"
WIFI_PASSWORD = "sesbianlex"

MQTT_BROKER = "broker.emqx.io"
MQTT_PORT = 1883
MQTT_CLIENT_ID = b"smartsort_esp32_01"

TOPIC_CMD = b"smartsort/ana_sofi/cmd"
TOPIC_TELEMETRIA = b"smartsort/ana_sofi/telemetria"
TOPIC_STATUS = b"smartsort/ana_sofi/status"
