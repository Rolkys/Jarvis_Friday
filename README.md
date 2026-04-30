markdown

# 🎙️ JARVIS + FRIDAY - Asistente Personal con IA Local

## 📋 Descripción

Sistema de asistente personal de código abierto con dos componentes:

- **JARVIS** (Raspberry Pi): Siempre encendido, escucha palabra de activación, programa tareas
- **FRIDAY** (PC con GPU): Procesa comandos con IA local (Ollama + Whisper), ejecuta macros

## 🏗️ Arquitectura

┌─────────────────┐ MQTT ┌─────────────────┐
│ JARVIS          │ ◄──► │ FRIDAY          │
│ (Raspberry Pi)  │      │(PC + GPU)       │
│                 │      │                 │
│ • Siempre on    │      │ • IA Local      │
│ • Wake word     │      │ • Whisper       │
│ • Tareas        │      │ • Ollama        │
│ • Sensores      │      │ • Macros        │
└─────────────────┘      └─────────────────┘
text


## 📦 Contenido del Proyecto

jarvis_friday_completo/
│
├── 00_prerrequisitos/ # Guías de instalación
│ ├── INSTALACION_RPI.md
│ ├── INSTALACION_PC.md
│ └── INSTALACION_RED.md
│
├── 01_jarvis_rpi/ # Código para Raspberry Pi
│ ├── jarvis.py # Asistente principal
│ ├── requirements.txt
│ ├── install.sh
│ ├── config.yaml
│ └── palabras_clave.txt
│
├── 02_friday_pc/ # Código para PC
│ ├── friday.py # Cerebro con IA
│ ├── requirements.txt
│ ├── install.bat
│ ├── config.yaml
│ └── Dockerfile (opcional)
│
├── 03_pruebas/ # Scripts de prueba
│ ├── test_mqtt.py
│ ├── test_ollama.py
│ ├── test_whisper.py
│ └── test_microfono.py
│
└── extra/ # Archivos adicionales
├── jarvis.service # Para arranque automático
└── HARDWARE_SHOPPING_LIST.md
text


## 🚀 Instalación Rápida

### En PC (Windows 11) - Friday

```powershell
# 1. Instalar dependencias
cd 02_friday_pc
pip install -r requirements.txt

# 2. Instalar Ollama desde https://ollama.com
ollama pull llama3.2:3b

# 3. Instalar Mosquitto (MQTT)
# Descargar de https://mosquitto.org/download

# 4. Configurar (editar config.yaml con tu MAC)
notepad config.yaml

# 5. Ejecutar Friday
python friday.py

En Raspberry Pi - Jarvis
bash

# 1. Copiar archivos a la RPi
scp -r 01_jarvis_rpi/* pi@raspberrypi.local:~/jarvis/

# 2. Conectar por SSH
ssh pi@raspberrypi.local

# 3. Ejecutar instalación
cd ~/jarvis
chmod +x install.sh
./install.sh

# 4. Editar configuración
nano config.yaml

# 5. Ejecutar Jarvis
source jarvis_env/bin/activate
python3 jarvis.py

🧪 Probar el Sistema
1. Probar MQTT
bash

cd 03_pruebas
python test_mqtt.py

2. Probar Ollama (IA)
bash

python test_ollama.py

3. Probar Whisper (voz a texto)
bash

python test_whisper.py

4. Probar micrófono
bash

python test_microfono.py

🎯 Comandos de Ejemplo
Lo que dices	Lo que hace
"Jarvis, enciende el ordenador"	Envía Wake-on-LAN al PC
"Jarvis, apaga el ordenador"	Apaga el PC
"Jarvis, qué hora es"	Responde con la hora
"Jarvis, abre YouTube"	Abre YouTube en el PC
"Jarvis, cómo estás"	Responde "Todo operativo"
📋 Requisitos de Hardware
Mínimo (50-60€)

    Raspberry Pi Zero 2 W

    MicroSD 32GB

    Micrófono USB

    PC con Windows/Linux

Recomendado (70-90€)

    Raspberry Pi 4 (4GB)

    Carcasa con ventilador

    Fuente oficial USB-C

    Micrófono USB

    Altavoz USB

🔧 Configuración Importante
Cambiar MAC del PC en config.yaml
yaml

# En Windows obtener MAC con:
ipconfig /all | findstr "Dirección física"

# Configurar en:
pc_mac: "AA:BB:CC:DD:EE:FF"

Activar Wake-on-LAN en Windows

    BIOS → Activar Wake-on-LAN

    Administrador de dispositivos → Tarjeta de red → Propiedades

    Wake on Magic Packet → Activado

🐛 Solución de Problemas
Problema	Solución
MQTT no conecta	net start mosquitto (Windows)
Ollama no responde	ollama serve en otra terminal
No se escucha micrófono	Ejecutar test_microfono.py primero
Porcupine no detecta	Usar "jarvis" en inglés
📚 Documentación Adicional

    Instalación completa en RPI

    Instalación en PC

    Configuración de red

    Lista de compras

📝 Licencia

MIT - Uso personal y educativo
🤝 Contribuciones

Proyecto personal - Tony Stark style

¡Disfruta de tu Jarvis personal! 🚀
text


---

## ✅ ¡HAS TERMINADO!

**Has copiado los 20 archivos del proyecto.**

Ahora tienes la estructura completa:

C:\jarvis_friday_completo
├── README.md
├── 00_prerrequisitos/ (3 archivos)
├── 01_jarvis_rpi/ (6 archivos)
├── 02_friday_pc/ (7 archivos)
├── 03_pruebas/ (4 archivos)
└── extra/ (2 archivos)
text


---

## 🚀 Siguientes pasos

1. **Prueba primero en tu PC:**
   - Instala Ollama y descarga el modelo
   - Ejecuta `python 02_friday_pc/friday.py`
   - Prueba comandos de texto

2. **Cuando tengas la Raspberry Pi:**
   - Sigue `00_prerrequisitos/INSTALACION_RPI.md`
   - Copia los archivos de `01_jarvis_rpi/`
   - Ejecuta `./install.sh`

3. **Configura la red:**
   - Sigue `00_prerrequisitos/INSTALACION_RED.md`
   - Asegúrate que RPi y PC se ven

4. **Pruebas:**
   - Ejecuta los scripts en `03_pruebas/`

---

**¿Alguna duda o quieres que modifique algún archivo antes de empezar?**