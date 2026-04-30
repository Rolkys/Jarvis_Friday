@echo off
echo ========================================
echo   FRIDAY - Instalacion en Windows
echo ========================================
echo.

echo [1/5] Instalando dependencias de Python...
pip install paho-mqtt requests PyYAML openai-whisper pyautogui wakeonlan

echo.
echo [2/5] Verificando Ollama...
ollama --version >nul 2>&1
if errorlevel 1 (
    echo ❌ Ollama no instalado
    echo    Descargar desde https://ollama.com
    echo    Luego ejecuta: ollama pull llama3.2:3b
) else (
    echo ✅ Ollama instalado
    echo    Ejecuta: ollama pull llama3.2:3b
)

echo.
echo [3/5] Verificando FFmpeg...
ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo ❌ FFmpeg no instalado
    echo    Instalar con: winget install ffmpeg
    echo    O descargar de gyan.dev
) else (
    echo ✅ FFmpeg instalado
)

echo.
echo [4/5] Verificando Mosquitto...
sc query mosquitto >nul 2>&1
if errorlevel 1 (
    echo ❌ Mosquitto no instalado
    echo    Descargar desde https://mosquitto.org/download
    echo    Instalar marcando la opcion "Service"
) else (
    echo ✅ Mosquitto instalado y ejecutandose
)

echo.
echo [5/5] Creando archivo de configuracion...
if not exist config.yaml (
    echo Creando config.yaml por defecto...
    (
        echo # Configuracion de Friday
        echo mqtt_broker: localhost
        echo mqtt_port: 1883
        echo ollama_url: http://localhost:11434
        echo ollama_modelo: llama3.2:3b
        echo whisper_modelo: base
        echo pc_mac: "AA:BB:CC:DD:EE:FF"
    ) > config.yaml
    echo ✅ config.yaml creado
    echo    EDITA este archivo con la MAC de tu PC
)

echo.
echo ========================================
echo   INSTALACION COMPLETADA
echo ========================================
echo.
echo Para ejecutar Friday:
echo   python friday.py
echo.
echo Para probar que todo funciona:
echo   python -c "import whisper; print('Whisper OK')"
echo   python -c "import pyautogui; print('PyAutoGUI OK')"
echo.
pause