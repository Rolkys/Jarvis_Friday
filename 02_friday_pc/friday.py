#!/usr/bin/env python3
"""
FRIDAY - Cerebro pesado en PC con GPU
Procesa comandos con IA local (Ollama + Whisper)
"""

import os
import sys
import json
import time
import base64
import tempfile
import subprocess
import threading
from datetime import datetime
from pathlib import Path
from typing import Optional

# Intentar importar dependencias
try:
    import paho.mqtt.client as mqtt
except ImportError:
    print("❌ pip install paho-mqtt")
    sys.exit(1)

try:
    import yaml
except ImportError:
    yaml = None

try:
    import requests
    HAS_REQUESTS = True
except ImportError:
    HAS_REQUESTS = False

try:
    import whisper
    HAS_WHISPER = True
except ImportError:
    HAS_WHISPER = False
    print("⚠️ Whisper no instalado. pip install openai-whisper")

try:
    import pyautogui
    HAS_PYAUTOGUI = True
except ImportError:
    HAS_PYAUTOGUI = False


# ============================================================================
# CONFIGURACIÓN
# ============================================================================

def cargar_configuracion():
    config_path = Path(__file__).parent / "config.yaml"
    valores_default = {
        "mqtt_broker": "localhost",
        "mqtt_port": 1883,
        "ollama_url": "http://localhost:11434",
        "ollama_modelo": "llama3.2:3b",
        "whisper_modelo": "base",
        "pc_mac": "AA:BB:CC:DD:EE:FF",
    }
    
    if yaml and config_path.exists():
        with open(config_path) as f:
            config = yaml.safe_load(f)
            valores_default.update(config)
    
    return valores_default


CONFIG = cargar_configuracion()


# ============================================================================
# CLIENTE MQTT
# ============================================================================

class FridayMQTT:
    def __init__(self):
        self.cliente = mqtt.Client()
        self.cliente.on_connect = self._al_conectar
        self.cliente.on_message = self._al_recibir
        
    def _al_conectar(self, client, userdata, flags, rc):
        print(f"✅ MQTT conectado a {CONFIG['mqtt_broker']}:{CONFIG['mqtt_port']}")
        self.cliente.subscribe("jarvis/comando")
        
    def _al_recibir(self, client, userdata, msg):
        try:
            data = json.loads(msg.payload)
            print(f"📩 Comando recibido: {data.get('tipo')}")
            self._procesar_comando(data)
        except Exception as e:
            print(f"Error: {e}")
            
    def _procesar_comando(self, data):
        tipo = data.get("tipo")
        contenido = data.get("contenido")
        
        if tipo == "audio":
            self._procesar_audio(contenido.get("audio"))
        elif tipo == "texto":
            self._procesar_texto(contenido)
        elif tipo == "encender_pc":
            self._encender_pc()
        else:
            self._procesar_texto(str(contenido))
            
    def _procesar_audio(self, audio_b64):
        if not HAS_WHISPER:
            self._enviar_respuesta("Whisper no disponible")
            return
            
        try:
            # Decodificar audio
            audio_bytes = base64.b64decode(audio_b64)
            
            # Guardar temporal
            with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
                f.write(audio_bytes)
                archivo_temp = f.name
                
            # Transcribir
            modelo = whisper.load_model(CONFIG["whisper_modelo"])
            resultado = modelo.transcribe(archivo_temp, language="es")
            os.unlink(archivo_temp)
            
            texto = resultado["text"].strip()
            print(f"📝 Transcripción: {texto}")
            
            # Procesar texto
            self._procesar_texto(texto)
            
        except Exception as e:
            print(f"Error en audio: {e}")
            self._enviar_respuesta(f"Error: {e}")
            
    def _procesar_texto(self, texto):
        print(f"🧠 Procesando: {texto}")
        
        # Comandos rápidos (sin IA)
        texto_lower = texto.lower()
        
        if "enciende el ordenador" in texto_lower or "encender pc" in texto_lower:
            self._encender_pc()
            self._enviar_respuesta("Encendiendo el ordenador")
            return
            
        if "apaga el ordenador" in texto_lower or "apagar pc" in texto_lower:
            self._enviar_respuesta("Apagando el ordenador en 10 segundos")
            threading.Thread(target=self._apagar_pc).start()
            return
            
        if "bloquea" in texto_lower and ("ordenador" in texto_lower or "pc" in texto_lower):
            self._bloquear_pc()
            self._enviar_respuesta("Ordenador bloqueado")
            return
            
        if "hora" in texto_lower:
            ahora = datetime.now().strftime("%H:%M")
            self._enviar_respuesta(f"Son las {ahora}")
            return
            
        if "fecha" in texto_lower or "día" in texto_lower:
            hoy = datetime.now().strftime("%d/%m/%Y")
            self._enviar_respuesta(f"Hoy es {hoy}")
            return
            
        if "cómo estás" in texto_lower or "que tal" in texto_lower:
            self._enviar_respuesta("Todo operativo, señor. ¿En qué puedo ayudarle?")
            return
            
        # Comandos de aplicaciones
        if "abre navegador" in texto_lower or "abre chrome" in texto_lower:
            self._abrir_navegador()
            self._enviar_respuesta("Abriendo navegador")
            return
            
        if "abre youtube" in texto_lower:
            self._abrir_youtube()
            self._enviar_respuesta("Abriendo YouTube")
            return
            
        # Usar IA para el resto
        respuesta = self._consultar_ollama(texto)
        self._enviar_respuesta(respuesta)
        
    def _consultar_ollama(self, prompt: str) -> str:
        if not HAS_REQUESTS:
            return "IA no disponible"
            
        try:
            respuesta = requests.post(
                f"{CONFIG['ollama_url']}/api/generate",
                json={
                    "model": CONFIG["ollama_modelo"],
                    "prompt": prompt,
                    "stream": False,
                    "options": {"temperature": 0.7}
                },
                timeout=30
            )
            
            if respuesta.status_code == 200:
                return respuesta.json().get("response", "No entendí")
            return f"Error Ollama: {respuesta.status_code}"
            
        except requests.exceptions.ConnectionError:
            return "No puedo conectar con Ollama. ¿Está el servicio iniciado?"
        except Exception as e:
            return f"Error: {e}"
            
    def _encender_pc(self):
        """Enciende el PC por Wake-on-LAN"""
        mac = CONFIG.get("pc_mac", "FF:FF:FF:FF:FF:FF")
        print(f"💻 Enviando WOL a {mac}")
        try:
            import wakeonlan
            wakeonlan.send_magic_packet(mac)
        except ImportError:
            # Alternativa con comando
            if sys.platform == "win32":
                # Windows - necesita wakeonlan.exe o usar Python puro
                print("Instala wakeonlan: pip install wakeonlan")
            else:
                subprocess.run(["wakeonlan", mac])
                
    def _apagar_pc(self):
        """Apaga el PC después de 10 segundos"""
        time.sleep(10)
        if sys.platform == "win32":
            subprocess.run("shutdown /s /t 0", shell=True)
        else:
            subprocess.run("shutdown -h now", shell=True)
            
    def _bloquear_pc(self):
        """Bloquea la sesión del PC"""
        if sys.platform == "win32":
            subprocess.run("rundll32.exe user32.dll,LockWorkStation", shell=True)
        else:
            subprocess.run("gnome-screensaver-command -l", shell=True)
            
    def _abrir_navegador(self):
        """Abre el navegador por defecto"""
        if sys.platform == "win32":
            subprocess.run("start chrome", shell=True)
        else:
            subprocess.run(["google-chrome", "--new-window"])
            
    def _abrir_youtube(self):
        """Abre YouTube en el navegador"""
        if sys.platform == "win32":
            subprocess.run("start https://www.youtube.com", shell=True)
        else:
            subprocess.run(["google-chrome", "--new-window", "https://www.youtube.com"])
            
    def _enviar_respuesta(self, texto):
        """Envía respuesta de vuelta a Jarvis"""
        msg = {
            "tipo": "respuesta",
            "hablar": texto,
            "timestamp": datetime.now().isoformat()
        }
        self.cliente.publish("friday/respuesta", json.dumps(msg))
        print(f"🔊 Friday: {texto}")
        
    def conectar(self):
        self.cliente.connect(CONFIG["mqtt_broker"], CONFIG["mqtt_port"], 60)
        self.cliente.loop_start()
        
    def desconectar(self):
        self.cliente.loop_stop()
        self.cliente.disconnect()


# ============================================================================
# MAIN
# ============================================================================

def main():
    print("""
    ╔══════════════════════════════════════╗
    ║     FRIDAY - CEREBRO PRINCIPAL       ║
    ║     IA Local + Macros                ║
    ╚══════════════════════════════════════╝
    """)
    
    # Verificar Ollama
    if HAS_REQUESTS:
        try:
            resp = requests.get(f"{CONFIG['ollama_url']}/api/tags", timeout=5)
            if resp.status_code == 200:
                print(f"✅ Ollama disponible")
            else:
                print(f"⚠️ Ollama responde pero con código {resp.status_code}")
        except:
            print(f"❌ Ollama no disponible en {CONFIG['ollama_url']}")
            print("   Instala Ollama desde https://ollama.com")
            print("   y ejecuta: ollama pull llama3.2:3b")
            
    # Iniciar MQTT
    mqtt_cliente = FridayMQTT()
    mqtt_cliente.conectar()
    
    print(f"\n✅ Friday listo. Broker MQTT: {CONFIG['mqtt_broker']}:{CONFIG['mqtt_port']}")
    print("   Presiona Ctrl+C para salir\n")
    
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        print("\n🛑 Friday apagado")
        mqtt_cliente.desconectar()


if __name__ == "__main__":
    main()