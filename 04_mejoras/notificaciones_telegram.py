#!/usr/bin/env python3
"""
NOTIFICACIONES POR TELEGRAM PARA JARVIS/FRIDAY
Envía mensajes, fotos y alertas al móvil
"""

import requests
import json
from pathlib import Path
from datetime import datetime

# Configuración - CAMBIAR ESTO DESPUÉS DE CREAR EL BOT
TOKEN = "TU_TOKEN_DE_TELEGRAM"  # Obtener de @BotFather
CHAT_ID = "TU_CHAT_ID"          # Obtener de @userinfobot


class NotificadorTelegram:
    def __init__(self, token=None, chat_id=None):
        self.token = token or TOKEN
        self.chat_id = chat_id or CHAT_ID
        self.base_url = f"https://api.telegram.org/bot{self.token}"
        
    def enviar_mensaje(self, mensaje):
        """Envía un mensaje de texto al móvil"""
        url = f"{self.base_url}/sendMessage"
        data = {
            "chat_id": self.chat_id,
            "text": mensaje,
            "parse_mode": "HTML"
        }
        
        try:
            response = requests.post(url, json=data, timeout=10)
            if response.status_code == 200:
                print(f"📱 Mensaje enviado: {mensaje[:50]}...")
                return True
            else:
                print(f"❌ Error: {response.text}")
                return False
        except Exception as e:
            print(f"❌ Error enviando mensaje: {e}")
            return False
    
    def enviar_foto(self, ruta_foto, caption=""):
        """Envía una foto al móvil"""
        url = f"{self.base_url}/sendPhoto"
        
        with open(ruta_foto, 'rb') as foto:
            files = {'photo': foto}
            data = {'chat_id': self.chat_id, 'caption': caption}
            
            try:
                response = requests.post(url, files=files, data=data, timeout=30)
                return response.status_code == 200
            except Exception as e:
                print(f"❌ Error enviando foto: {e}")
                return False
    
    def enviar_alerta_movimiento(self, tipo="movimiento", ruta_foto=None):
        """Envía alerta personalizada de movimiento"""
        hora = datetime.now().strftime("%H:%M:%S")
        fecha = datetime.now().strftime("%d/%m/%Y")
        
        mensaje = f"""
        🚨 <b>ALERTA DE SEGURIDAD - JARVIS</b> 🚨

        📋 <b>Tipo:</b> {tipo}
        ⏰ <b>Hora:</b> {hora}
        📅 <b>Fecha:</b> {fecha}
        📍 <b>Ubicación:</b> Puerta principal

        ⚠️ Se ha detectado actividad.
        """
        
        if ruta_foto and Path(ruta_foto).exists():
            self.enviar_foto(ruta_foto, mensaje)
        else:
            self.enviar_mensaje(mensaje)
    
    def enviar_saludo(self, nombre):
        """Envía saludo cuando alguien conocido se acerca"""
        hora = datetime.now().strftime("%H:%M")
        mensaje = f"👋 <b>¡Hola {nombre}!</b>\n\nJarvis te da la bienvenida. Son las {hora}."
        self.enviar_mensaje(mensaje)
    
    def enviar_recordatorio(self, tarea, hora):
        """Envía recordatorio programado"""
        mensaje = f"⏰ <b>RECORDATORIO</b>\n\n{tarea}\n\nHora: {hora}"
        self.enviar_mensaje(mensaje)
    
    def enviar_estado_pc(self, estado):
        """Envía estado del PC (encendido/apagado)"""
        hora = datetime.now().strftime("%H:%M:%S")
        mensaje = f"💻 <b>Estado del PC</b>\n\n{estado}\n⏰ {hora}"
        self.enviar_mensaje(mensaje)


def configurar_telegram():
    """Ayuda para configurar Telegram paso a paso"""
    print("=" * 50)
    print("📱 CONFIGURACIÓN DE TELEGRAM")
    print("=" * 50)
    print("""
    1️⃣ Crear un bot en Telegram:
        - Abre Telegram y busca @BotFather
        - Envía: /newbot
        - Elige un nombre para tu bot (ej: JarvisBot)
        - Elige un username (ej: jarvis_notify_bot)
        - Guarda el TOKEN que te da BotFather
    
    2️⃣ Obtener tu CHAT_ID:
        - Busca @userinfobot en Telegram
        - Envía /start
        - Te dará tu ID (ej: 123456789)
    
    3️⃣ Configurar en este archivo:
        TOKEN = "el_token_que_te_dio_BotFather"
        CHAT_ID = "tu_chat_id"
    """)
    
    token = input("\n📝 Pega tu TOKEN: ").strip()
    chat_id = input("📝 Pega tu CHAT_ID: ").strip()
    
    # Guardar configuración
    config = {"token": token, "chat_id": chat_id}
    with open("telegram_config.json", "w") as f:
        json.dump(config, f)
    
    # Probar
    notif = NotificadorTelegram(token, chat_id)
    if notif.enviar_mensaje("✅ Jarvis conectado correctamente a Telegram"):
        print("\n✅ Configuración exitosa!")
        print("   Ahora edita el archivo y cambia TOKEN y CHAT_ID")
    else:
        print("\n❌ Error. Verifica token y chat_id")


if __name__ == "__main__":
    print("=" * 50)
    print("📱 PRUEBA DE NOTIFICACIONES TELEGRAM")
    print("=" * 50)
    
    # Verificar configuración
    if TOKEN == "TU_TOKEN_DE_TELEGRAM":
        print("⚠️ Primero configura el bot de Telegram")
        configurar_telegram()
    else:
        notif = NotificadorTelegram()
        notif.enviar_mensaje("🧪 Prueba de conexión desde Jarvis")
        print("✅ Mensaje de prueba enviado. Revisa tu Telegram")