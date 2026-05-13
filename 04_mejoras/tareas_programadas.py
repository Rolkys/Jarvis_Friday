#!/usr/bin/env python3
"""
TAREAS PROGRAMADAS PARA JARVIS
Permite programar acciones en el tiempo
Ejemplos:
- "Jarvis, mañana a las 9 enciende el ordenador"
- "Jarvis, dentro de 30 minutos recuérdame llamar a mamá"
- "Jarvis, todos los días a las 8 abre el navegador"
"""

from apscheduler.schedulers.background import BackgroundScheduler
from apscheduler.jobstores.sqlalchemy import SQLAlchemyJobStore
from apscheduler.triggers.cron import CronTrigger
from apscheduler.triggers.interval import IntervalTrigger
from datetime import datetime, timedelta
import json
import os
import re
from pathlib import Path


class ProgramadorTareas:
    def __init__(self, mqtt_client=None):
        # Base de datos persistente (las tareas no se pierden al reiniciar)
        db_path = Path(__file__).parent / "tareas.sqlite"
        jobstores = {
            'default': SQLAlchemyJobStore(url=f'sqlite:///{db_path}')
        }

        self.scheduler = BackgroundScheduler(jobstores=jobstores)
        self.mqtt_client = mqtt_client
        self.acciones_disponibles = self.cargar_acciones()

    def cargar_acciones(self):
        """Carga las acciones disponibles que puede ejecutar"""
        return {
            "encender_pc": self._encender_pc,
            "apagar_pc": self._apagar_pc,
            "enviar_notificacion": self._enviar_notificacion,
            "abrir_navegador": self._abrir_navegador,
            "abrir_youtube": self._abrir_youtube,
            "recordatorio": self._recordatorio,
            "hablar": self._hablar,
            "bloquear_pc": self._bloquear_pc,
        }

    # ============================================
    # ACCIONES DISPONIBLES
    # ============================================

    def _encender_pc(self, params=None):
        """Enciende el PC por Wake-on-LAN"""
        print(f"⏰ [{datetime.now().strftime('%H:%M:%S')}] TAREA: Encendiendo PC")
        try:
            import wakeonlan
            mac = params.get("mac", "AA:BB:CC:DD:EE:FF") if params else "AA:BB:CC:DD:EE:FF"
            wakeonlan.send_magic_packet(mac)
            self._notificar("PC encendido por tarea programada")
        except Exception as e:
            print(f"   Error: {e}")

    def _apagar_pc(self, params=None):
        """Apaga el PC"""
        print(f"⏰ [{datetime.now().strftime('%H:%M:%S')}] TAREA: Apagando PC")
        import subprocess
        if os.name == 'nt':  # Windows
            subprocess.run("shutdown /s /t 0", shell=True)
        else:  # Linux
            subprocess.run("shutdown -h now", shell=True)

    def _enviar_notificacion(self, params=None):
        """Envía notificación por Telegram"""
        mensaje = params.get("mensaje", "Tarea programada ejecutada") if params else "Tarea programada"
        print(f"⏰ [{datetime.now().strftime('%H:%M:%S')}] NOTIFICACION: {mensaje}")
        try:
            from notificaciones_telegram import NotificadorTelegram
            notif = NotificadorTelegram()
            notif.enviar_mensaje(mensaje)
        except:
            pass

    def _abrir_navegador(self, params=None):
        """Abre el navegador"""
        print(f"⏰ [{datetime.now().strftime('%H:%M:%S')}] TAREA: Abriendo navegador")
        import subprocess
        if os.name == 'nt':
            subprocess.run("start chrome", shell=True)
        else:
            subprocess.run(["google-chrome"])

    def _abrir_youtube(self, params=None):
        """Abre YouTube"""
        print(f"⏰ [{datetime.now().strftime('%H:%M:%S')}] TAREA: Abriendo YouTube")
        import subprocess
        if os.name == 'nt':
            subprocess.run("start https://youtube.com", shell=True)
        else:
            subprocess.run(["google-chrome", "https://youtube.com"])

    def _recordatorio(self, params=None):
        """Envía recordatorio por voz y notificación"""
        mensaje = params.get("mensaje", "Recordatorio") if params else "Recordatorio"
        print(f"⏰ [{datetime.now().strftime('%H:%M:%S')}] RECORDATORIO: {mensaje}")

        # Notificación por telegram
        self._enviar_notificacion({"mensaje": f"🔔 RECORDATORIO: {mensaje}"})

        # Hablar si es posible
        self._hablar({"mensaje": mensaje})

    def _hablar(self, params=None):
        """Hace que Jarvis hable"""
        mensaje = params.get("mensaje", "") if params else ""
        if mensaje:
            print(f"🔊 Jarvis dice: {mensaje}")
            try:
                import subprocess
                subprocess.run(["espeak", "-v", "es", mensaje], timeout=5)
            except:
                pass

    def _bloquear_pc(self, params=None):
        """Bloquea el PC"""
        print(f"⏰ [{datetime.now().strftime('%H:%M:%S')}] TAREA: Bloqueando PC")
        import subprocess
        if os.name == 'nt':
            subprocess.run("rundll32.exe user32.dll,LockWorkStation", shell=True)

    def _notificar(self, mensaje):
        """Envía notificación por MQTT a Jarvis"""
        if self.mqtt_client:
            try:
                import json
                self.mqtt_client.publish("friday/respuesta", json.dumps({"hablar": mensaje}))
            except:
                pass

    # ============================================
    # PROGRAMACIÓN DE TAREAS
    # ============================================

    def programar_una_vez(self, accion, fecha_hora, params=None):
        """
        Programa una tarea para una fecha específica

        Ejemplo:
        programar_una_vez("encender_pc", datetime(2024, 1, 15, 9, 0, 0))
        programar_una_vez("recordatorio", datetime.now() + timedelta(minutes=5), {"mensaje": "Hola"})
        """
        if accion not in self.acciones_disponibles:
            print(f"❌ Acción '{accion}' no existe")
            return False

        tarea_id = f"{accion}_{fecha_hora.strftime('%Y%m%d_%H%M%S')}"

        self.scheduler.add_job(
            self.acciones_disponibles[accion],
            'date',
            run_date=fecha_hora,
            args=[params],
            id=tarea_id
        )
        print(f"✅ Programado: {accion} el {fecha_hora.strftime('%d/%m/%Y %H:%M:%S')}")
        return True

    def programar_diario(self, accion, hora_str, params=None, dias=None):
        """
        Programa una tarea diaria a una hora específica

        Ejemplo:
        programar_diario("encender_pc", "09:00")
        programar_diario("apagar_pc", "23:00", dias=["lunes", "martes", "miercoles", "jueves", "viernes"])
        """
        if accion not in self.acciones_disponibles:
            print(f"❌ Acción '{accion}' no existe")
            return False

        hora_parts = hora_str.split(':')
        hora = int(hora_parts[0])
        minuto = int(hora_parts[1]) if len(hora_parts) > 1 else 0

        # Si se especifican días, usar cron con day_of_week
        if dias:
            dias_map = {"lunes": 0, "martes": 1, "miercoles": 2, "jueves": 3,
                        "viernes": 4, "sabado": 5, "domingo": 6}
            dias_num = [dias_map[d.lower()] for d in dias if d.lower() in dias_map]
            cron_trigger = CronTrigger(day_of_week=dias_num, hour=hora, minute=minuto)
            tarea_id = f"{accion}_diario_{hora_str}_{'_'.join(dias)}"
        else:
            cron_trigger = CronTrigger(hour=hora, minute=minuto)
            tarea_id = f"{accion}_diario_{hora_str}"

        self.scheduler.add_job(
            self.acciones_disponibles[accion],
            cron_trigger,
            args=[params],
            id=tarea_id
        )
        dias_texto = f" (solo {', '.join(dias)})" if dias else ""
        print(f"✅ Programado: {accion} todos los días a las {hora_str}{dias_texto}")
        return True

    def programar_intervalo(self, accion, minutos, params=None):
        """
        Programa una tarea que se repite cada X minutos

        Ejemplo:
        programar_intervalo("recordatorio", 30, {"mensaje": "Recordatorio cada 30 min"})
        """
        if accion not in self.acciones_disponibles:
            print(f"❌ Acción '{accion}' no existe")
            return False

        trigger = IntervalTrigger(minutes=minutos)
        tarea_id = f"{accion}_intervalo_{minutos}min"

        self.scheduler.add_job(
            self.acciones_disponibles[accion],
            trigger,
            args=[params],
            id=tarea_id
        )
        print(f"✅ Programado: {accion} cada {minutos} minutos")
        return True

    def programar_recordatorio(self, mensaje, fecha_hora):
        """Programa un recordatorio simple"""
        return self.programar_una_vez("recordatorio", fecha_hora, {"mensaje": mensaje})

    # ============================================
    # PARSER DE COMANDOS EN ESPAÑOL
    # ============================================

    def parse_comando(self, texto):
        """
        Parsea comandos de voz en español y programa la tarea

        Ejemplos:
        "mañana a las 9 enciende el ordenador"
        "dentro de 30 minutos recuérdame llamar a mamá"
        "todos los días a las 8 abre el navegador"
        "el lunes a las 10 abre youtube"
        """
        texto = texto.lower()

        # ====================================
        # Tarea única en fecha específica
        # ====================================

        # "mañana a las 9"
        if "mañana" in texto:
            fecha = datetime.now() + timedelta(days=1)
            match = re.search(r'a las (\d+):?(\d+)?', texto)
            if match:
                hora = int(match.group(1))
                minuto = int(match.group(2)) if match.group(2) else 0
                fecha = fecha.replace(hour=hora, minute=minuto, second=0)

                return self._extraer_accion_y_programar(texto, fecha)

        # "el lunes a las 15:30"
        dias = {"lunes": 0, "martes": 1, "miercoles": 2, "jueves": 3,
                "viernes": 4, "sabado": 5, "domingo": 6}
        for dia, offset in dias.items():
            if dia in texto:
                hoy = datetime.now()
                dias_hasta = (offset - hoy.weekday()) % 7
                if dias_hasta == 0:
                    dias_hasta = 7
                fecha = hoy + timedelta(days=dias_hasta)
                match = re.search(r'a las (\d+):?(\d+)?', texto)
                if match:
                    hora = int(match.group(1))
                    minuto = int(match.group(2)) if match.group(2) else 0
                    fecha = fecha.replace(hour=hora, minute=minuto, second=0)
                    return self._extraer_accion_y_programar(texto, fecha)

        # ====================================
        # Tarea dentro de X tiempo
        # ====================================

        # "dentro de 30 minutos"
        match = re.search(r'dentro de (\d+) (minuto|minutos|hora|horas)', texto)
        if match:
            cantidad = int(match.group(1))
            unidad = match.group(2)
            if "hora" in unidad:
                fecha = datetime.now() + timedelta(hours=cantidad)
            else:
                fecha = datetime.now() + timedelta(minutes=cantidad)
            return self._extraer_accion_y_programar(texto, fecha)

        # ====================================
        # Tarea recurrente diaria
        # ====================================

        # "todos los días a las 8"
        if "todos los días" in texto or "cada día" in texto:
            match = re.search(r'a las (\d+):?(\d+)?', texto)
            if match:
                hora = int(match.group(1))
                minuto = int(match.group(2)) if match.group(2) else 0
                hora_str = f"{hora:02d}:{minuto:02d}"

                # Determinar acción
                if "enciende" in texto:
                    return self.programar_diario("encender_pc", hora_str)
                elif "apaga" in texto:
                    return self.programar_diario("apagar_pc", hora_str)
                elif "abre navegador" in texto:
                    return self.programar_diario("abrir_navegador", hora_str)
                elif "abre youtube" in texto:
                    return self.programar_diario("abrir_youtube", hora_str)

        return False

    def _extraer_accion_y_programar(self, texto, fecha):
        """Extrae la acción del texto y la programa"""

        # Recordatorio
        recordatorio_match = re.search(r'recuérdame (.+)', texto)
        if recordatorio_match:
            mensaje = recordatorio_match.group(1).strip()
            return self.programar_recordatorio(mensaje, fecha)

        # Acciones directas
        if "enciende el ordenador" in texto:
            return self.programar_una_vez("encender_pc", fecha)
        elif "apaga el ordenador" in texto:
            return self.programar_una_vez("apagar_pc", fecha)
        elif "abre navegador" in texto:
            return self.programar_una_vez("abrir_navegador", fecha)
        elif "abre youtube" in texto:
            return self.programar_una_vez("abrir_youtube", fecha)
        elif "bloquea" in texto:
            return self.programar_una_vez("bloquear_pc", fecha)

        print(f"⚠️ No se entendió la acción en: {texto}")
        return False

    # ============================================
    # GESTIÓN DE TAREAS
    # ============================================

    def iniciar(self):
        """Inicia el scheduler"""
        self.scheduler.start()
        print("✅ Programador de tareas iniciado")
        self.listar_tareas()

    def listar_tareas(self):
        """Lista todas las tareas programadas"""
        jobs = self.scheduler.get_jobs()
        if jobs:
            print(f"\n📋 Tareas programadas ({len(jobs)}):")
            for job in jobs:
                print(f"   - {job.id} → Próxima: {job.next_run_time}")
        else:
            print("📋 No hay tareas programadas")
        return jobs

    def cancelar_tarea(self, tarea_id):
        """Cancela una tarea específica"""
        try:
            self.scheduler.remove_job(tarea_id)
            print(f"✅ Tarea '{tarea_id}' cancelada")
            return True
        except:
            print(f"❌ Tarea '{tarea_id}' no encontrada")
            return False

    def cancelar_todas(self):
        """Cancela todas las tareas programadas"""
        jobs = self.scheduler.get_jobs()
        for job in jobs:
            self.scheduler.remove_job(job.id)
        print(f"✅ Canceladas {len(jobs)} tareas")

    def detener(self):
        """Detiene el scheduler"""
        self.scheduler.shutdown()
        print("⏰ Programador de tareas detenido")


# ============================================
# PRUEBA
# ============================================

if __name__ == "__main__":
    print("=" * 50)
    print("⏰ PRUEBA DE TAREAS PROGRAMADAS")
    print("=" * 50)

    prog = ProgramadorTareas()
    prog.iniciar()

    # Ejemplo: recordatorio en 1 minuto
    futuro = datetime.now() + timedelta(minutes=1)
    prog.programar_recordatorio("Prueba: Jarvis funcionando correctamente", futuro)

    # Ejemplo: tarea diaria comentada por seguridad
    # prog.programar_diario("encender_pc", "09:00", dias=["lunes", "martes", "miercoles", "jueves", "viernes"])

    print("\n📝 Las tareas programadas se guardan en tareas.sqlite")
    print("   (no se pierden al reiniciar el programa)")
    print("\nPresiona Ctrl+C para salir...")

    try:
        import time
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        prog.detener()
