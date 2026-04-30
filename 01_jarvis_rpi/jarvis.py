#!/usr/bin/env python3
"""
JARVIS - Asistente siempre encendido en Raspberry Pi
Escucha palabra de activación, programa tareas, se comunica con Friday
LEE LAS PALABRAS CLAVE DESDE palabras_clave.txt
"""

import os
import sys
import json
import time
import re
import signal
import threading
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

# Intentar importar módulos opcionales
try:
    import paho.mqtt.client as mqtt
    HAS_MQTT = True
except ImportError:
    HAS_MQTT = False
    print("❌ Falta paho-mqtt")

try:
    import yaml
    HAS_YAML = True
except ImportError:
    HAS_YAML = False

try:
    import pvporcupine
    HAS_PORCUPINE = True
except ImportError:
    HAS_PORCUPINE = False

try:
    import pyaudio
    import wave
    HAS_AUDIO = True
except ImportError:
    HAS_AUDIO = False


# ============================================================================
# CARGA DE PALABRAS CLAVE DESDE ARCHIVO TXT
# ============================================================================

def cargar_palabras_clave():
    """
    Carga palabras clave desde palabras_clave.txt
    El archivo debe tener una palabra por línea
    Las primeras son palabras de activación
    """
    palabras = {
        "wake": [],      # Palabras para activar a Jarvis
        "comandos": []   # Comandos (se guardan pero se usan en Friday)
    }
    
    ruta = Path(__file__).parent / "palabras_clave.txt"
    
    if not ruta.exists():
        print("⚠️ No se encuentra palabras_clave.txt")
        print("   Usando 'jarvis' como palabra por defecto")
        palabras["wake"] = ["jarvis"]
        return palabras
    
    with open(ruta, 'r', encoding='utf-8') as f:
        for linea in f:
            linea = linea.strip()
            # Saltar líneas vacías y comentarios
            if not linea or linea.startswith('#'):
                continue
            
            # Si tiene | es formato compuesto, lo simplificamos
            if '|' in linea:
                partes = linea.split('|')
                frase = partes[0].strip().lower()
                tipo = partes[1].strip().lower() if len(partes) > 1 else "wake"
                
                if tipo == "wake":
                    palabras["wake"].append(frase)
                else:
                    palabras["comandos"].append(frase)
            else:
                # Línea simple, es palabra de activación
                palabras["wake"].append(linea.lower())
    
    # Asegurar que hay al menos una palabra
    if not palabras["wake"]:
        palabras["wake"] = ["jarvis"]
    
    print(f"📝 Cargadas {len(palabras['wake'])} palabras de activación:")
    for p in palabras["wake"][:3]:
        print(f"     - {p}")
    if len(palabras["wake"]) > 3:
        print(f"     ... y {len(palabras['wake'])-3} más")
    
    return palabras


PALABRAS = cargar_palabras_clave()


# ============================================================================
# CONFIGURACIÓN
# ============================================================================

def cargar_configuracion():
    config_path = Path(__file__).parent / "config.yaml"
    valores_default = {
        "mqtt_broker": "localhost",
        "mqtt_port": 1883,
        "pc_mac": "AA:BB:CC:DD:EE:FF",
        "pc_ip": "192.168.1.100",
        "segundos_grabacion": 4,
    }
    
    if HAS_YAML and config_path.exists():
        with open(config_path) as f:
            config = yaml.safe_load(f)
            valores_default.update(config)
    
    return valores_default


CONFIG = cargar_configuracion()


# ============================================================================
# CLASE PRINCIPAL JARVIS
# ============================================================================

class Jarvis:
    def __init__(self):
        self.mqtt_cliente = None
        self.porcupine = None
        self.flujo_audio = None
        self.pa = None
        self.ejecutando = True
        self.palabra_usada = PALABRAS["wake"][0]  # Primera palabra del archivo
        
    def iniciar_mqtt(self):
        if not HAS_MQTT:
            print("❌ MQTT no disponible")
            return False
            
        self.mqtt_cliente = mqtt.Client()
        self.mqtt_cliente.on_connect = self._al_conectar_mqtt
        self.mqtt_cliente.on_message = self._al_recibir_mqtt
        
        try:
            self.mqtt_cliente.connect(CONFIG["mqtt_broker"], CONFIG["mqtt_port"], 60)
            self.mqtt_cliente.loop_start()
            print(f"✅ MQTT conectado a {CONFIG['mqtt_broker']}:{CONFIG['mqtt_port']}")
            return True
        except Exception as e:
            print(f"❌ Error MQTT: {e}")
            return False
            
    def _al_conectar_mqtt(self, client, userdata, flags, rc):
        print(f"✅ MQTT conectado (código: {rc})")
        self.mqtt_cliente.subscribe("friday/respuesta")
        
    def _al_recibir_mqtt(self, client, userdata, msg):
        try:
            data = json.loads(msg.payload)
            print(f"📩 Mensaje de Friday: {data}")
            if "hablar" in data:
                self.hablar(data["hablar"])
        except Exception as e:
            print(f"Error en MQTT: {e}")
            
    def enviar_a_friday(self, tipo_comando, contenido):
        if self.mqtt_cliente:
            msg = {
                "tipo": tipo_comando,
                "contenido": contenido,
                "timestamp": datetime.now().isoformat()
            }
            self.mqtt_cliente.publish("jarvis/comando", json.dumps(msg))
            print(f"📤 Enviado a Friday: {tipo_comando}")
            
    def iniciar_palabra_activacion(self):
        if not HAS_PORCUPINE or not HAS_AUDIO:
            print("⚠️ Palabra de activación no disponible")
            return False
            
        try:
            # Usar la PRIMERA palabra del archivo palabras_clave.txt
            self.palabra_usada = PALABRAS["wake"][0]
            print(f"🔧 Configurando palabra de activación: '{self.palabra_usada}'")
            
            self.porcupine = pvporcupine.create(keywords=[self.palabra_usada])
            self.pa = pyaudio.PyAudio()
            self.flujo_audio = self.pa.open(
                rate=self.porcupine.sample_rate,
                channels=1,
                format=pyaudio.paInt16,
                input=True,
                frames_per_buffer=self.porcupine.frame_length
            )
            print(f"🎤 Palabra de activación '{self.palabra_usada}' activada")
            return True
        except Exception as e:
            print(f"❌ Error palabra de activación: {e}")
            print("   Porcupine solo acepta palabras en inglés o las entrenadas")
            print("   Prueba con: 'jarvis', 'computer', 'hey google', 'alexa'")
            return False
            
    def escuchar_palabra_activacion(self):
        if not self.porcupine or not self.flujo_audio:
            return False
            
        try:
            pcm = self.flujo_audio.read(self.porcupine.frame_length)
            pcm_int = [int.from_bytes(pcm[i:i+2], 'little', signed=True) 
                      for i in range(0, len(pcm), 2)]
            
            if self.porcupine.process(pcm_int) >= 0:
                print(f"\n🎯 ¡'{self.palabra_usada}' detectado!")
                return True
            return False
        except Exception as e:
            print(f"Error: {e}")
            return False
            
    def grabar_audio(self):
        if not HAS_AUDIO:
            return None
            
        try:
            pa = pyaudio.PyAudio()
            stream = pa.open(
                format=pyaudio.paInt16,
                channels=1,
                rate=16000,
                input=True,
                frames_per_buffer=1024
            )
            
            frames = []
            for _ in range(0, int(16000 / 1024 * CONFIG["segundos_grabacion"])):
                data = stream.read(1024)
                frames.append(data)
                
            stream.stop_stream()
            stream.close()
            pa.terminate()
            
            import base64
            audio_bytes = b''.join(frames)
            return base64.b64encode(audio_bytes).decode('utf-8')
            
        except Exception as e:
            print(f"Error grabando: {e}")
            return None
            
    def hablar(self, texto):
        print(f"🔊 Jarvis: {texto}")
        try:
            subprocess.run(["espeak", "-v", "es", texto], timeout=5)
        except:
            print(f"(Simulado: {texto})")
            
    def encender_pc(self):
        print("💻 Enviando Wake-on-LAN...")
        mac = CONFIG["pc_mac"]
        try:
            subprocess.run(["wakeonlan", mac], timeout=5)
            self.hablar("Enviando orden de encendido al ordenador")
        except:
            self.enviar_a_friday("encender_pc", {"mac": mac})
            
    def ejecutar(self):
        print("""
    ╔══════════════════════════════════════╗
    ║     JARVIS - ASISTENTE PERSONAL      ║
    ║     Siempre escuchando...            ║
    ╚══════════════════════════════════════╝
        """)
        
        # Inicializar
        self.iniciar_mqtt()
        activacion_disponible = self.iniciar_palabra_activacion()
        
        if not activacion_disponible:
            print("\n⚠️ Modo texto - escribe comandos manualmente:")
            self.modo_texto()
            return
            
        print(f"\n✅ Jarvis listo. Di '{self.palabra_usada}' para comenzar\n")
        
        # Bucle principal
        while self.ejecutando:
            if self.escuchar_palabra_activacion():
                self.hablar("¿Dime?")
                
                # Grabar comando
                audio_b64 = self.grabar_audio()
                if audio_b64:
                    self.enviar_a_friday("audio", {"audio": audio_b64})
                    
            time.sleep(0.05)
            
    def modo_texto(self):
        """Modo de prueba sin micrófono"""
        while self.ejecutando:
            cmd = input("\nTú: ")
            if cmd.lower() in ["salir", "exit"]:
                break
            if "enciende" in cmd and "ordenador" in cmd:
                self.encender_pc()
            else:
                self.enviar_a_friday("texto", cmd)
                
    def apagar(self):
        self.ejecutando = False
        if self.flujo_audio:
            self.flujo_audio.close()
        if self.pa:
            self.pa.terminate()
        if self.porcupine:
            self.porcupine.delete()
        if self.mqtt_cliente:
            self.mqtt_cliente.loop_stop()
        print("\n🛑 Jarvis apagado")


# ============================================================================
# MAIN
# ============================================================================

if __name__ == "__main__":
    jarvis = Jarvis()
    
    def signal_handler(sig, frame):
        jarvis.apagar()
        sys.exit(0)
        
    signal.signal(signal.SIGINT, signal_handler)
    
    try:
        jarvis.ejecutar()
    except KeyboardInterrupt:
        jarvis.apagar()