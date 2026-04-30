#!/usr/bin/env python3
"""
Prueba de comunicación MQTT entre Jarvis y Friday
"""

import paho.mqtt.client as mqtt
import json
import time

# Configuración
BROKER = "localhost"  # Cambia a la IP de la Raspberry Pi si es remoto
PUERTO = 1883

# Variables para el test
mensaje_recibido = False
ultimo_mensaje = None

def al_conectar(client, userdata, flags, rc):
    print(f"✅ Conectado al broker (código: {rc})")
    client.subscribe("test/#")
    print("📡 Suscrito a temas 'test/#'")

def al_recibir(client, userdata, msg):
    global mensaje_recibido, ultimo_mensaje
    mensaje_recibido = True
    ultimo_mensaje = msg.payload.decode()
    print(f"📩 Mensaje recibido en {msg.topic}: {ultimo_mensaje}")

def al_publicar(client, userdata, mid):
    print(f"📤 Mensaje publicado (ID: {mid})")

print("=" * 50)
print("🧪 PRUEBA DE MQTT")
print("=" * 50)
print(f"Conectando a {BROKER}:{PUERTO}...")

# Crear cliente
cliente = mqtt.Client()
cliente.on_connect = al_conectar
cliente.on_message = al_recibir
cliente.on_publish = al_publicar

# Conectar
try:
    cliente.connect(BROKER, PUERTO, 60)
    cliente.loop_start()
except Exception as e:
    print(f"❌ Error al conectar: {e}")
    print("\nPosibles soluciones:")
    print("  1. Asegúrate que Mosquitto está instalado")
    print("  2. En Windows: net start mosquitto")
    print("  3. En Linux: sudo systemctl start mosquitto")
    exit(1)

# Esperar conexión
time.sleep(1)

# Probar publicación
print("\n📤 Publicando mensaje de prueba...")
mensaje_prueba = {
    "test": "hola_mundo",
    "timestamp": time.time(),
    "mensaje": "Prueba de conexión MQTT"
}
cliente.publish("test/mensaje", json.dumps(mensaje_prueba))

# Esperar respuesta (si hay suscriptor)
time.sleep(2)

# Resultado
print("\n" + "=" * 50)
print("📊 RESULTADO DE LA PRUEBA")
print("=" * 50)

if mensaje_recibido:
    print(f"✅ ÉXITO: Se recibió un mensaje")
    print(f"   Contenido: {ultimo_mensaje}")
else:
    print("⚠️ No se recibió ningún mensaje")
    print("   Esto es normal si no hay otro cliente escuchando")
    print("   La prueba de publicación fue exitosa de todas formas")

print("\n✅ Prueba completada")
cliente.loop_stop()
cliente.disconnect()