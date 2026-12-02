# SMART-SORT
### Sistema automatizado de clasificación y monitoreo de objetos por color

**Universidad Tecnológica de Pereira**  
**Programa:** Ingeniería Electrónica  
**Asignatura:** Programación II  
**Integrantes:** Sofía Tatiana Rubio Cuéllar y Ana Sofía Escobar Ibarra  
**Docente:** Juan Pablo Tabares Cardona  

---

<p align="center">
  <!-- IMAGEN: foto del prototipo completo (banda, ESP32, sensores y compartimientos) -->
  <img src="interfaz/assets/readme/smart-sort-prototipo.png" width="750" alt="Prototipo Smart-Sort">
</p>

<p align="center">
  <!-- OPCIONAL: GIF o video corto del prototipo funcionando -->
  <img src="interfaz/assets/readme/demo.gif" width="750" alt="Demostración de Smart-Sort en funcionamiento">
</p>

---

## Tabla de contenido

1. [Descripción del proyecto](#1-descripción-del-proyecto)
2. [Objetivos del sistema](#2-objetivos-del-sistema)
3. [Funcionamiento general](#3-funcionamiento-general)
4. [Arquitectura del sistema](#4-arquitectura-del-sistema)
5. [Componentes electrónicos](#5-componentes-electrónicos)
6. [Firmware del ESP32](#6-firmware-del-esp32)
7. [Comunicación MQTT](#7-comunicación-mqtt)
8. [Interfaz gráfica](#8-interfaz-gráfica)
9. [Tecnologías utilizadas](#9-tecnologías-utilizadas)
10. [Instalación y ejecución](#10-instalación-y-ejecución)
11. [Calibración](#11-calibración)
12. [Solución de problemas](#12-solución-de-problemas)
13. [Estado de desarrollo y limitaciones](#13-estado-de-desarrollo-y-limitaciones)
14. [Estructura del repositorio](#14-estructura-del-repositorio)
15. [Licencia](#15-licencia)

---

## 1. Descripción del proyecto

**Smart-Sort** es un prototipo de clasificación automatizada de objetos por color, desarrollado con un microcontrolador ESP32 y el lenguaje MicroPython. Su propósito es identificar objetos de diferentes colores y dirigirlos hacia compartimientos específicos mediante una banda transportadora.

El sistema utiliza un sensor infrarrojo (TCRT5000) para detectar la presencia de objetos y un sensor de color TCS230 para identificar las categorías rojo, verde y azul. A partir de la información obtenida, el microcontrolador procesa los datos y controla los actuadores encargados del desplazamiento y la clasificación.

Además, cuenta con una interfaz gráfica desarrollada en Python con el framework Flet, que se comunica con el ESP32 mediante **MQTT** para visualizar el estado del sistema en tiempo real, enviar comandos de control, consultar estadísticas y supervisar los registros de clasificación.

## 2. Objetivos del sistema

- Automatizar el proceso de clasificación de objetos según su color.
- Implementar la adquisición y el procesamiento de datos mediante sensores.
- Controlar una banda transportadora y un mecanismo de direccionamiento.
- Comunicar el ESP32 con una interfaz gráfica mediante el protocolo MQTT.
- Desarrollar una interfaz gráfica para visualizar y supervisar el funcionamiento del sistema.
- Organizar el software mediante una estructura modular que facilite su mantenimiento y ampliación.

## 3. Funcionamiento general

El proceso de clasificación se desarrolla mediante las siguientes etapas:

1. El sistema permanece inicialmente detenido hasta recibir una orden de inicio, ya sea desde el pulsador físico o desde la interfaz gráfica.
2. La banda transportadora comienza a desplazarse.
3. El sensor infrarrojo detecta la presencia de un objeto.
4. El motor se detiene para permitir la lectura del sensor de color TCS230.
5. El ESP32 procesa las frecuencias obtenidas y determina la categoría del objeto.
6. El servomotor adopta la posición correspondiente para direccionar el objeto.
7. El ESP32 publica el resultado por MQTT y la banda reanuda su movimiento.
8. La interfaz gráfica actualiza los contadores, la tabla de registros y las gráficas.

<p align="center">
  <!-- IMAGEN: diagrama de flujo del funcionamiento -->
  <img src="interfaz/assets/readme/diagrama-funcionamiento.png" width="750" alt="Diagrama de funcionamiento">
</p>

## 4. Arquitectura del sistema

El ESP32 y la interfaz gráfica no se comunican directamente: ambos se conectan a un bróker MQTT, que actúa como intermediario.

```text
┌──────────────┐   telemetría / status    ┌──────────────┐   telemetría / status    ┌──────────────────┐
│    ESP32     │ ───────────────────────► │ Bróker MQTT  │ ───────────────────────► │ Interfaz (Flet)  │
│ (MicroPython)│ ◄─────────────────────── │ (EMQX)       │ ◄─────────────────────── │ (Python)         │
└──────┬───────┘          comandos        └──────────────┘          comandos        └──────────────────┘
       │
       ├── Sensor IR + Sensor de color TCS230
       └── Motor DC (L298N) + Servomotor + LEDs
```

<p align="center">
  <!-- OPCIONAL: diagrama de arquitectura en imagen -->
  <img src="interfaz/assets/readme/arquitectura.png" width="750" alt="Arquitectura del sistema">
</p>

## 5. Componentes electrónicos

| Componente | Función |
|---|---|
| ESP32 | Procesamiento de información, control general y comunicación Wi-Fi/MQTT. |
| Sensor de color TCS230 | Identificación de los colores mediante la medición de frecuencias. |
| Sensor infrarrojo TCRT5000 | Detección de presencia de objetos. |
| Motor DC | Movimiento de la banda transportadora. |
| Driver L298N | Control del motor y regulación de velocidad mediante PWM. |
| Servomotor | Direccionamiento de los objetos clasificados. |
| LED verde y LED rojo | Indicadores visuales del estado del sistema. |
| Pulsador | Inicio y detención local del sistema. |
| Fuente externa | Alimentación del motor DC a través del L298N. |

### 5.1. Conexiones electrónicas

| Elemento | Pin ESP32 |
|---|---|
| Pulsador | GPIO 15 |
| Sensor IR | GPIO 4 |
| TCS230 S0 / S1 | GPIO 16 / 17 |
| TCS230 S2 / S3 | GPIO 5 / 18 |
| TCS230 OUT | GPIO 19 |
| L298N IN1 / IN2 / ENA | GPIO 25 / 26 / 14 |
| Servomotor | GPIO 13 |
| LED verde / LED rojo | GPIO 22 / 23 |

**Consideración eléctrica:** el motor DC debe alimentarse mediante una fuente externa conectada al driver L298N. No debe alimentarse directamente desde los pines del ESP32. Es importante compartir GND entre los módulos que lo requieran.

<p align="center">
  <!-- IMAGEN: esquema de conexiones electrónicas -->
  <img src="interfaz/assets/readme/conexiones-electronicas.png" width="750" alt="Conexiones electrónicas">
</p>

## 6. Firmware del ESP32

El firmware está desarrollado en **MicroPython** y se encarga de controlar los componentes electrónicos, ejecutar la lógica de clasificación y comunicarse con la interfaz mediante MQTT. Su estructura modular separa la configuración, la lectura de sensores, el control de actuadores y el funcionamiento general.

### 6.1. Funcionalidades principales

- **Control de banda transportadora:** encendido, regulación de velocidad mediante PWM y detención del motor.
- **Lectura de sensores:** detección de objetos mediante el sensor infrarrojo y adquisición de frecuencias RGB con el TCS230.
- **Clasificación por color:** procesamiento de las lecturas para identificar objetos rojos, verdes y azules.
- **Modos de clasificación:** modo `Aleatorio` (usa la lectura real del sensor) y modos forzados `Solo Rojo`, `Solo Verde` y `Solo Azul`.
- **Escala de frecuencia del TCS230:** configurable en 2 %, 20 % o 100 % según la iluminación.
- **Control del servomotor:** posicionamiento según la categoría identificada.
- **Control local y remoto:** inicio y detención mediante el pulsador o mediante comandos MQTT.
- **Conectividad:** conexión a Wi-Fi, publicación de telemetría y recepción de comandos por MQTT.
- **Indicadores visuales:** LEDs para representar los estados de funcionamiento.

### 6.2. Organización del firmware

```text
firmware/
├── main.py                # Lógica principal, Wi-Fi y MQTT
├── config.py              # Pines, posiciones del servo y parámetros de red (NO se sube al repositorio)
├── config.example.py      # Plantilla de config.py con valores de ejemplo
├── sensores.py            # Gestión de sensores IR, botón y TCS230
└── actuadores.py          # Control del motor, servomotor y LEDs
```

## 7. Comunicación MQTT

### 7.1. Parámetros de conexión

| Parámetro | Valor |
|---|---|
| Bróker | `broker.emqx.io` |
| Puerto | `1883` |
| Comandos (interfaz → ESP32) | `smartsort/ana_sofi/cmd` |
| Telemetría (ESP32 → interfaz) | `smartsort/ana_sofi/telemetria` |
| Estado de conexión del ESP32 | `smartsort/ana_sofi/status` |

El tópico `status` usa el mecanismo *Last Will*: si el ESP32 se desconecta de forma inesperada, el bróker publica automáticamente `{"estado": "offline"}`.

### 7.2. Comandos (tópico `cmd`)

| Comando | Ejemplo de mensaje | Acción |
|---|---|---|
| `marcha` | `{"tipo": "marcha", "en_marcha": true}` | Inicia o detiene el sistema. |
| `velocidad` | `{"tipo": "velocidad", "valor": 60}` | Ajusta la velocidad de la banda (0–100 %). |
| `frecuencia` | `{"tipo": "frecuencia", "escala": "20%"}` | Cambia la escala del TCS230 (`2%`, `20%` o `100%`). |
| `modo` | `{"tipo": "modo", "valor": "Solo Rojo"}` | Selecciona el modo de clasificación. |
| `reiniciar` | `{"tipo": "reiniciar"}` | Detiene el sistema. |

### 7.3. Telemetría (tópico `telemetria`)

| Tipo | Ejemplo de mensaje |
|---|---|
| `estado` | `{"tipo": "estado", "en_marcha": true, "origen": "boton_fisico"}` |
| `clasificacion` | `{"tipo": "clasificacion", "color": "Rojo", "raw": {"R": 120, "G": 60, "B": 55}}` |
| `evento` | `{"tipo": "evento", "mensaje": "Color no reconocido en sensor TCS230"}` |

### 7.4. Estado de conexión (tópico `status`)

```json
{"estado": "online"}
{"estado": "offline"}
```

## 8. Interfaz gráfica

La aplicación de supervisión de **Smart-Sort** está desarrollada en Python con el framework **Flet**. Tiene una interfaz de estilo industrial, organizada en módulos independientes. Se conecta al bróker MQTT para recibir la telemetría del ESP32 y enviarle comandos; incluye también una simulación manual para probar la visualización sin el hardware.

### 8.1. Dashboard principal

- Indicador del estado del sistema (en marcha o detenido) y del estado de la conexión MQTT.
- Contadores de objetos rojos, verdes, azules y total.
- Botón para iniciar o detener el sistema.
- Botón de simulación manual de detección y clasificación de objetos.
- Gráficas estadísticas de clasificación y de actividad.
- Tabla con los últimos registros procesados.
- Galería de objetos clasificados.

<p align="center">
  <!-- IMAGEN: captura del dashboard principal -->
  <img src="interfaz/assets/readme/dashboard.png" width="850" alt="Dashboard principal de Smart-Sort">
</p>

### 8.2. Control y motor

Contiene los controles que se envían al ESP32 por MQTT:

- Velocidad de la banda (0–100 %).
- Escala de frecuencia del TCS230 (2 %, 20 % o 100 %).
- Modo de clasificación (`Aleatorio`, `Solo Rojo`, `Solo Verde`, `Solo Azul`).
- Reinicio de contadores e historial.

<p align="center">
  <!-- IMAGEN: captura de la vista de control y motor -->
  <img src="interfaz/assets/readme/control-motor.png" width="850" alt="Vista de control y motor">
</p>

### 8.3. Eventos y alertas

Presenta un registro cronológico de las acciones realizadas, los cambios de estado, la conexión con el bróker y las notificaciones generadas por el sistema.

<p align="center">
  <!-- IMAGEN: captura de la vista de eventos y alertas -->
  <img src="interfaz/assets/readme/eventos-alertas.png" width="850" alt="Vista de eventos y alertas">
</p>

### 8.4. Organización de la interfaz

```text
interfaz/
├── assets/                 # Recursos gráficos e ícono de la aplicación
├── main.py                 # Punto de entrada y lógica principal
├── cliente_mqtt.py         # Cliente MQTT (conexión, comandos y telemetría)
├── paleta_colores.py       # Colores de la interfaz
├── estilos.py              # Estilos, bordes y efectos visuales
├── navegacion.py           # Navegación entre las vistas
├── graficas.py             # Gráficas estadísticas
├── galeria.py              # Galería de objetos clasificados
├── tablas.py               # Tablas y registros
└── vistas.py               # Vistas de control y eventos
```

## 9. Tecnologías utilizadas

| Tecnología | Aplicación |
|---|---|
| Python | Desarrollo de la aplicación gráfica. |
| Flet | Construcción de la interfaz de usuario. |
| paho-mqtt | Cliente MQTT de la interfaz. |
| MicroPython | Programación del ESP32. |
| umqtt.simple | Cliente MQTT del ESP32. |
| MQTT (EMQX) | Comunicación entre el ESP32 y la interfaz. |
| ESP32 | Control del sistema electrónico. |
| Sensor TCS230 | Detección de color. |
| Driver L298N | Control del motor DC. |
| PyCharm | Entorno de desarrollo. |
| Git y GitHub | Control de versiones y alojamiento del código. |

## 10. Instalación y ejecución

### 10.1. Clonar el repositorio

```bash
git clone https://github.com/hsiliex/Smart-Sort.git
cd Smart-Sort
```

### 10.2. Ejecutar la interfaz gráfica

Ingresar a la carpeta de la interfaz e instalar las dependencias:

```bash
cd interfaz
pip install -r requirements.txt
```

Contenido del archivo `requirements.txt`:

```text
flet
flet-charts
paho-mqtt>=2.0
```

> `cliente_mqtt.py` usa `mqtt.CallbackAPIVersion.VERSION2`, por lo que requiere **paho-mqtt 2.0 o superior**.

Ejecutar la aplicación:

```bash
python main.py
```

Si el bróker no está disponible, la interfaz sigue funcionando y puede usarse la simulación manual.

### 10.3. Configurar y cargar el firmware

1. Copiar la plantilla de configuración:

   ```bash
   cp firmware/config.example.py firmware/config.py
   ```

2. Editar `firmware/config.py` con los datos de su red Wi-Fi:

   ```python
   WIFI_SSID = "nombre_de_tu_red"
   WIFI_PASSWORD = "tu_contraseña"
   ```

   > **Importante:** `config.py` contiene credenciales y está incluido en el `.gitignore`. No lo subas al repositorio.

3. Verificar que el ESP32 tenga MicroPython instalado y que incluya `umqtt.simple` (si no, instalarlo con `mpremote mip install umqtt.simple`).
4. Conectar el ESP32 al computador.
5. Transferir los archivos de la carpeta `firmware/` a la placa, con Thonny, `mpremote` o el plugin de MicroPython de PyCharm:

   ```bash
   mpremote connect <PUERTO> fs cp firmware/*.py :
   ```

6. Reiniciar la placa. El archivo `main.py` se ejecuta automáticamente al arrancar.
7. En la consola serial debe aparecer algo similar a:

   ```text
   Iniciando firmware Smart-Sort...
   Wi-Fi conectado. IP: 192.168.x.x
   MQTT conectado y suscrito a: b'smartsort/ana_sofi/cmd'
   ```

### 10.4. Versiones utilizadas

| Elemento | Versión |
|---|---|
| Python | _(completar)_ |
| Flet | _(completar)_ |
| paho-mqtt | _(completar)_ |
| MicroPython | _(completar)_ |

## 11. Calibración

El prototipo requiere ajustes según la iluminación y los objetos utilizados:

- **Posiciones del servomotor:** los valores de `posicion_rojo`, `posicion_verde` y `posicion_azul` en `firmware/actuadores.py` son valores de prueba. Deben ajustarse según la geometría de los compartimientos.
- **Umbrales de color:** la función `leer_color()` en `firmware/sensores.py` compara las frecuencias R, G y B con factores fijos (por ejemplo, 1.2 y 1.3). Si los colores no se reconocen bien, estos factores deben ajustarse con lecturas reales.
- **Escala de frecuencia del TCS230:** se puede cambiar desde la interfaz. Se recomienda 2 % con mucha luz, 20 % con luz normal y 100 % con poca luz.
- **Iluminación:** conviene que la zona de lectura esté protegida de la luz ambiente para obtener lecturas estables.

## 12. Solución de problemas

| Problema | Posible causa y solución |
|---|---|
| El ESP32 no conecta al Wi-Fi | Revisar `WIFI_SSID` y `WIFI_PASSWORD` en `config.py`. El ESP32 solo soporta redes de 2.4 GHz. |
| La interfaz muestra "Desconectado" | Verificar la conexión a internet y que el puerto 1883 no esté bloqueado por la red. |
| La interfaz está conectada pero el ESP32 aparece "Offline" | Revisar que el ESP32 esté encendido, conectado al Wi-Fi y usando los mismos tópicos. |
| Error `ModuleNotFoundError: paho` | Instalar las dependencias con `pip install -r requirements.txt`. |
| Error `ImportError: umqtt.simple` en el ESP32 | Instalar la librería con `mpremote mip install umqtt.simple`. |
| El color se reconoce mal | Ajustar la escala de frecuencia, proteger el sensor de la luz ambiente y recalibrar los umbrales (sección 11). |
| El motor no se mueve | Verificar la fuente externa del L298N, el GND común y la velocidad configurada. |

## 13. Estado de desarrollo y limitaciones

El proyecto cuenta con dos componentes principales, integrados mediante MQTT:

- **Firmware:** desarrollado en MicroPython para controlar sensores y actuadores, y publicar la telemetría del sistema.
- **Interfaz gráfica:** desarrollada en Python y Flet, con supervisión en tiempo real, estadísticas, controles y registros.

**Limitaciones conocidas:**

- Solo clasifica tres categorías: rojo, verde y azul. Otros colores se reportan como "no reconocido".
- La calibración de umbrales y posiciones del servo es manual.
- El bróker `broker.emqx.io` es público y no tiene autenticación: cualquier persona que conozca el tópico podría enviar comandos. Es adecuado para un prototipo académico, pero no para un uso real.
- La comunicación depende de una conexión a internet.

**Posibles mejoras futuras:**

- Usar un bróker propio con usuario, contraseña y TLS.
- Calibración automática del sensor de color.
- Reconocimiento de más colores.
- Almacenamiento histórico de las clasificaciones.

## 14. Estructura del repositorio

```text
Smart-Sort/
├── firmware/               # Código MicroPython del ESP32
├── interfaz/               # Aplicación gráfica en Flet
├── .gitignore
├── LICENSE
└── README.md
``