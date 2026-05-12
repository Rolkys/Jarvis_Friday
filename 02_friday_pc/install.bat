@echo off
echo ========================================
echo   FRIDAY - Instalacion en Windows
echo ========================================
echo.

echo [1/7] Instalando dependencias base...
pip install paho-mqtt requests PyYAML openai-whisper pyautogui wakeonlan

echo.
echo [2/7] Instalando reconocimiento facial...
pip install face-recognition opencv-python

echo.
echo [3/7] Instalando notificaciones Telegram...
pip install python-telegram-bot

echo.
echo [4/7] Instalando tareas programadas...
pip install apscheduler python-dateutil psutil

echo.
echo [5/7] Verificando Ollama...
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
echo [6/7] Verificando FFmpeg...
ffmpeg -version >nul 2>&1
if errorlevel 1 (
    echo ❌ FFmpeg no instalado
    echo    Instalar con: winget install ffmpeg
) else (
    echo ✅ FFmpeg instalado
)

echo.
echo [7/7] Creando archivo de configuracion...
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
echo Para probar reconocimiento facial:
echo   cd ..\04_mejoras
echo   python reconocimiento_facial.py
echo.
pause