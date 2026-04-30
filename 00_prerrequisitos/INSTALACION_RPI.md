# Instalación de Jarvis en Raspberry Pi

## 1. Grabar Sistema Operativo

```bash
# Descargar Raspberry Pi Imager desde:
https://www.raspberrypi.com/software/

# Seleccionar:
Raspberry Pi OS Lite (64-bit)

2. Configuración Inicial
bash

# Habilitar SSH (crear archivo vacío llamado 'ssh' en la SD)
# Configurar WiFi (crear wpa_supplicant.conf)

# Conectar por SSH
ssh pi@raspberrypi.local
# contraseña: raspberry

3. Actualizar Sistema
bash

sudo apt update && sudo apt upgrade -y
sudo apt install -y python3-pip python3-venv git ffmpeg


4. Instalar MQTT Broker
bash

sudo apt install -y mosquitto mosquitto-clients
sudo systemctl enable mosquitto
sudo systemctl start mosquitto

5. Configurar Audio
bash

# Probar micrófono
arecord -l

# Probar altavoz
speaker-test -t wav -c 2

6. Instalar Dependencias Python
bash

python3 -m venv jarvis_env
source jarvis_env/bin/activate
pip install paho-mqtt pyyaml pvporcupine pyaudio

