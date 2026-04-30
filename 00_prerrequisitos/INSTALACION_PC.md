# Instalación de Friday en PC con Windows 11

## 1. Instalar Python

- Descargar de python.org (versión 3.10, 3.11, 3.12)
- **IMPORTANTE:** Marca "Add Python to PATH"

```powershell
python --version

2. Instalar Ollama (IA Local)
powershell

# Descargar de ollama.com
# O con winget:
winget install Ollama.Ollama

# Descargar modelo
ollama pull llama3.2:3b
ollama pull qwen2.5:3b

# Probar
ollama run llama3.2:3b "Hola"

3. Instalar FFmpeg
powershell

winget install ffmpeg
# o descargar de gyan.dev

4. Instalar Whisper
powershell

pip install openai-whisper

5. Instalar Mosquitto (MQTT)

    Descargar de mosquitto.org/download

    Instalar marcando "Service"

    Añadir a PATH: C:\Program Files\mosquitto

powershell

net start mosquitto

6. Instalar Dependencias Python
powershell

pip install paho-mqtt pyyaml pyautogui requests torch

7. Verificar GPU AMD (RX 580)
powershell

# Instalar DirectML para aceleración
pip install torch-directml

# Probar
python -c "import torch_directml; print(torch_directml.device())"