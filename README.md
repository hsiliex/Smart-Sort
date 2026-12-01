# SMART-SORT
### Sistema automatizado de clasificación y monitoreo de objetos por color

**Universidad Tecnológica de Pereira**  
**Programa:** Ingeniería Electrónica  
**Asignatura:** Programación II  
**Integrantes:** Sofía Tatiana Rubio Cuéllar y Ana Sofía Escobar Ibarra  
**Docente:** Juan Pablo Tabares Cardona  

---

<p align="center">
  <img src="interfaz/assets/readme/smart-sort-prototipo.png" width="750" alt="Prototipo Smart-Sort">
</p>

---

## 1. Descripción del proyecto

**Smart-Sort** es un prototipo de clasificación automatizada de objetos por color, desarrollado mediante un microcontrolador ESP32 y el lenguaje de programación MicroPython. Su propósito es identificar objetos de diferentes colores y dirigirlos hacia compartimientos específicos mediante una banda transportadora.

El sistema utiliza un sensor infrarrojo para detectar la presencia de objetos y un sensor de color TCS230 para identificar las categorías rojo, verde y azul. A partir de la información obtenida, el microcontrolador procesa los datos y controla los actuadores encargados del desplazamiento y la clasificación.

Adicionalmente, cuenta con una interfaz gráfica desarrollada en Python utilizando el framework Flet, diseñada para visualizar el estado del sistema, consultar estadísticas y supervisar los registros de clasificación.

## 2. Objetivos del sistema

- Automatizar el proceso de clasificación de objetos según su color.
- Implementar la adquisición y el procesamiento de datos mediante sensores.
- Controlar una banda transportadora y un mecanismo de direccionamiento.
- Desarrollar una interfaz gráfica para visualizar y supervisar el funcionamiento del sistema.
- Organizar el software mediante una estructura modular que facilite su mantenimiento y ampliación.

## 3. Funcionamiento general

El proceso de clasificación se desarrolla mediante las siguientes etapas:

1. El sistema permanece inicialmente detenido hasta recibir una orden de inicio.
2. La banda transportadora comienza a desplazarse.
3. El sensor infrarrojo detecta la presencia de un objeto.
4. El motor se detiene para permitir la lectura del sensor de color TCS230.
5. El ESP32 procesa las frecuencias obtenidas y determina la categoría del objeto.
6. El servomotor adopta la posición correspondiente para direccionar el objeto.
7. Se actualizan los contadores y el sistema continúa con el proceso de clasificación.

<p align="center">
  <img src="interfaz/assets/readme/diagrama-funcionamiento.png" width="750" alt="Diagrama de funcionamiento">
</p>

## 4. Componentes electrónicos

| Componente | Función |
|---|---|
| ESP32 | Procesamiento de información y control general del sistema. |
| Sensor de color TCS230 | Identificación de los colores mediante la medición de frecuencias. |
| Sensor infrarrojo (IR) | Detección de presencia de objetos. |
| Motor DC | Movimiento de la banda transportadora. |
| Driver L298N | Control del motor y regulación de velocidad mediante PWM. |
| Servomotor | Direccionamiento de los objetos clasificados. |
| LED verde y LED rojo | Indicadores visuales del estado del sistema. |
| Pulsador | Inicio y detención local del sistema. |

### 4.1. Conexiones electrónicas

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
  <img src="interfaz/assets/readme/conexiones-electronicas.png" width="750" alt="Conexiones electrónicas">
</p>

## 5. Firmware del ESP32

El firmware está desarrollado en **MicroPython** y se encarga de controlar los componentes electrónicos y ejecutar la lógica de clasificación.

Su estructura modular permite separar las configuraciones, la lectura de sensores, el control de actuadores y el funcionamiento general.

### 5.1. Funcionalidades principales

- **Control de banda transportadora:** encendido, regulación de velocidad mediante PWM y detención del motor.
- **Lectura de sensores:** detección de objetos mediante el sensor infrarrojo y adquisición de frecuencias RGB con el TCS230.
- **Clasificación por color:** procesamiento de las lecturas para identificar objetos rojos, verdes y azules.
- **Control del servomotor:** posicionamiento según la categoría identificada y retorno a una posición de reposo.
- **Control local:** inicio y detención del sistema mediante un pulsador.
- **Indicadores visuales:** utilización de LEDs para representar los estados de funcionamiento y las alertas.

### 5.2. Organización del firmware

```text
firmware/
├── main.py          # Lógica principal del sistema
├── config.py        # Configuración de pines y posiciones del servo
├── sensores.py      # Gestión de sensores IR, botón y TCS230
└── actuadores.py    # Control del motor, servomotor y LEDs
```

## 6. Interfaz gráfica

La aplicación de supervisión de **Smart-Sort** está desarrollada en Python utilizando el framework **Flet**. Cuenta con una interfaz de estilo industrial, organizada mediante módulos independientes para facilitar la administración de sus componentes visuales y funcionalidades.

Actualmente, la interfaz trabaja con datos simulados localmente. Esto permite probar las funciones de visualización, control y registro sin depender de una conexión física con el ESP32.

### 6.1. Dashboard principal

Permite consultar la información general del sistema mediante:

- Indicador de estado: en marcha o detenido.
- Contadores de objetos rojos, verdes, azules y total.
- Botón para iniciar o detener la simulación.
- Simulación manual de detección y clasificación de objetos.
- Gráficas estadísticas de clasificación.
- Tabla con los últimos registros procesados.
- Visualización de la actividad del sistema.

<p align="center">
  <img src="interfaz/assets/readme/dashboard.png" width="850" alt="Dashboard principal de Smart-Sort">
</p>

### 6.2. Control y motor

Contiene las opciones para supervisar y modificar los parámetros de la simulación, como la velocidad de la banda, los modos de clasificación y el reinicio de los contadores e historial.

<p align="center">
  <img src="interfaz/assets/readme/control-motor.png" width="850" alt="Vista de control y motor">
</p>

### 6.3. Eventos y alertas

Presenta un registro cronológico de las acciones realizadas, los cambios de estado y las notificaciones generadas durante la simulación.

<p align="center">
  <img src="interfaz/assets/readme/eventos-alertas.png" width="850" alt="Vista de eventos y alertas">
</p>

### 6.4. Organización de la interfaz

```text
interfaz/
├── assets/                 # Recursos gráficos e ícono de la aplicación
├── main.py                 # Punto de entrada y lógica principal
├── paleta_colores.py       # Colores de la interfaz
├── estilos.py              # Estilos, bordes y efectos visuales
├── navegacion.py           # Navegación entre las vistas
├── graficas.py             # Gráficas estadísticas
├── galeria.py              # Galería de objetos clasificados
├── tablas.py               # Tablas y registros
└── vistas.py               # Vistas de control y eventos
```

## 7. Tecnologías utilizadas

| Tecnología | Aplicación |
|---|---|
| Python | Desarrollo de la aplicación gráfica. |
| Flet | Construcción de la interfaz de usuario. |
| MicroPython | Programación del ESP32. |
| ESP32 | Control del sistema electrónico. |
| Sensor TCS230 | Detección de color. |
| Driver L298N | Control del motor DC. |
| PyCharm | Entorno de desarrollo. |
| Git y GitHub | Control de versiones y alojamiento del código. |

## 8. Instalación y ejecución

### 8.1. Clonar el repositorio

```bash
git clone https://github.com/hsiliex/Smart-Sort.git
```

### 8.2. Ejecutar la interfaz gráfica

Ingresar a la carpeta de la interfaz:

```bash
cd Smart-Sort/interfaz
```

Instalar las dependencias:

```bash
pip install flet flet-charts
```

Ejecutar la aplicación:

```bash
python main.py
```

### 8.3. Ejecutar el firmware

Para trabajar con el sistema físico:

1. Conectar la ESP32 al computador.
2. Abrir el proyecto en PyCharm con el soporte para MicroPython.
3. Configurar la conexión con la placa.
4. Transferir los archivos de la carpeta `firmware` a la ESP32.
5. Ejecutar el archivo `main.py` desde el dispositivo.

## 9. Estado de desarrollo

El proyecto cuenta con dos componentes principales:

- **Firmware:** desarrollado en MicroPython para controlar los sensores y actuadores conectados al ESP32.
- **Interfaz gráfica:** desarrollada en Python y Flet, con funciones de supervisión, estadísticas, controles y registros mediante simulación local.

La comunicación entre el firmware y la interfaz gráfica mediante MQTT se contempla como una integración posterior. Por tanto, actualmente la interfaz no recibe datos en tiempo real directamente desde la ESP32.

## 10. Autores

**Sofía Tatiana Rubio Cuéllar**  
**Ana Sofía Escobar Ibarra**

Ingeniería Electrónica  
Universidad Tecnológica de Pereira

**Asignatura:** Programación II  
**Docente:** Juan Pablo Tabares Cardona

---

<p align="center">
  <strong>SMART-SORT</strong><br>
  Sistema automatizado de clasificación y monitoreo de objetos por color.
</p>
