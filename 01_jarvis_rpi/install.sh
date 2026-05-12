#!/bin/bash
# Script de instalacion para Jarvis en Raspberry Pi

set -e 
echo "========================================="
echo "  JARVIS - Instalación en Raspberry Pi"
echo "========================================="

# Actualizar sistea

echo "Actualizando el sistema..."
sudo apt update && sudo apt upgrade -y

# Instalar dependencias
echo "Instalando dependencias..."
sudo apt install -y python3-pip python3-venv portaudio19-dev git ffmpeg espeak mosquitto mosquitto-clients

# Crear directorio de trabajo

echo "Creando directorio de trabajo..."
mkdir -p ~/jarvis

# Copiar archivos (si existen en el directorio actual)

if [-f "jarvis.py"]; then
    cp jarvis.py ~/jarvis/
    cp requirements.txt ~/jarvis/
    cp config.yaml ~/jarvis/ 2>/dev/null || true
    cp palabras_clave.txt ~/jarvis/ 2>/dev/null || true
    echo "Archivos copiados a ~/jarvis/"
else
    echo "No se encontraron archivos de Jarvis."
        echo "   Copia manualmente jarvis.py, requirements.txt, config.yaml y palabras_clave.txt a ~/jarvis/"
fi

# Crear entorno virtual 
echo "creando entorno virtual..."
cd ~/jarvis
python3 -m venv jarvis_env
source ~/jarvis_env/bin/activate 

#instalar librerias de python
echo "Instalando librerías de Python..."
pip install --upgrade pip
pip install paho-mqtt PyYAML pvporcupine pyaudio

#configurar MQTT brocker

echo "Configurando MQTT..."
sudo systemctl enable mosquitto
sudo systemctl start mosquitto

#configuracion permisos de audo

echo "Configurando permisos de audio..."
sudo usermod -aG audio pi

echo ""
echo "Instalación comlpetada"
echo ""
echo "ANTES DE EJECUTR: "
echo "1. Edita el archivo config.yaml con la MAC de tu PC."
echo "2. Conecta el micrófono y los altavoz."
echo "3. prueba el micrófono con: arecord -l"
echo ""
echo "Para iniciar Jarvis:"
echo "1. cd ~/jarvis"
echo "source jarvis_env/bin/activate"
echo "python jarvis.py"
echo ""
echo "para que Jarvis se inicie automáticamente"
echo "sudo nano /etc/systemd/system/jarvis.service"
echo "(copia el contenido de extra/jarvis.service)"
