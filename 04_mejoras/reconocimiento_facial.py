#!/usr/bin/env python3
"""
RECONOCIMIENTO FACIAL PARA JARVIS/FRIDAY
Detecta y reconoce caras, saluda por nombre
"""

import cv2
import face_recognition
import numpy as np
import os
import pickle
from pathlib import Path
from datetime import datetime
import json

# Configuración
RUTA_CARAS = Path(__file__).parent / "known_faces"
RUTA_ENCODINGS = Path(__file__).parent / "face_encodings.pkl"
CAMARA_ID = 0  # 0 para cámara por defecto


class ReconocimientoFacial:
    def __init__(self):
        self.known_face_encodings = []
        self.known_face_names = []
        self.cargar_caras_conocidas()
        self.ultimo_saludo = {}
        self.video_capture = None
        
    def cargar_caras_conocidas(self):
        """Carga las fotos de la carpeta known_faces"""
        if RUTA_ENCODINGS.exists():
            # Cargar desde archivo guardado
            with open(RUTA_ENCODINGS, 'rb') as f:
                data = pickle.load(f)
                self.known_face_encodings = data['encodings']
                self.known_face_names = data['names']
            print(f"✅ Cargadas {len(self.known_face_names)} cara(s) conocida(s)")
            return
        
        # Escanear carpeta de fotos
        if not RUTA_CARAS.exists():
            RUTA_CARAS.mkdir(parents=True)
            print(f"📁 Creada carpeta {RUTA_CARAS}")
            print("   Añade fotos con el formato: nombre.jpg")
            return
            
        for archivo in RUTA_CARAS.iterdir():
            if archivo.suffix.lower() in ['.jpg', '.jpeg', '.png']:
                nombre = archivo.stem
                print(f"📸 Procesando: {nombre}")
                
                # Cargar imagen
                imagen = face_recognition.load_image_file(archivo)
                encodings = face_recognition.face_encodings(imagen)
                
                if encodings:
                    self.known_face_encodings.append(encodings[0])
                    self.known_face_names.append(nombre)
                    print(f"   ✅ Cara detectada")
                else:
                    print(f"   ⚠️ No se detectó cara en {archivo.name}")
        
        # Guardar para próxima vez
        if self.known_face_encodings:
            with open(RUTA_ENCODINGS, 'wb') as f:
                pickle.dump({'encodings': self.known_face_encodings, 'names': self.known_face_names}, f)
        
        print(f"✅ Cargadas {len(self.known_face_names)} cara(s) conocida(s)")
    
    def iniciar_camara(self):
        """Inicia la cámara para detección continua"""
        self.video_capture = cv2.VideoCapture(CAMARA_ID)
        if not self.video_capture.isOpened():
            print("❌ No se pudo abrir la cámara")
            return False
        return True
    
    def detectar_caras(self, on_detect=None, on_saludo=None):
        """Bucle de detección de caras"""
        if not self.video_capture:
            self.iniciar_camara()
        
        print("👁️ Reconocimiento facial activado. Presiona 'q' para salir")
        
        while True:
            ret, frame = self.video_capture.read()
            if not ret:
                break
            
            # Reducir tamaño para ir más rápido
            small_frame = cv2.resize(frame, (0, 0), fx=0.5, fy=0.5)
            rgb_small_frame = cv2.cvtColor(small_frame, cv2.COLOR_BGR2RGB)
            
            # Detectar caras
            face_locations = face_recognition.face_locations(rgb_small_frame)
            face_encodings = face_recognition.face_encodings(rgb_small_frame, face_locations)
            
            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                # Comparar con caras conocidas
                matches = face_recognition.compare_faces(self.known_face_encodings, face_encoding)
                name = "Desconocido"
                
                if True in matches:
                    first_match_index = matches.index(True)
                    name = self.known_face_names[first_match_index]
                    
                    # Saludo si no se ha saludado recientemente
                    ahora = datetime.now()
                    if name not in self.ultimo_saludo or (ahora - self.ultimo_saludo[name]).seconds > 300:
                        self.ultimo_saludo[name] = ahora
                        if on_saludo:
                            on_saludo(name)
                        if on_detect:
                            on_detect(name)
                
                # Dibujar rectángulo
                top *= 2
                right *= 2
                bottom *= 2
                left *= 2
                
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
                cv2.rectangle(frame, (left, bottom - 35), (right, bottom), (0, 255, 0), cv2.FILLED)
                cv2.putText(frame, name, (left + 6, bottom - 6), cv2.FONT_HERSHEY_DUPLEX, 0.8, (255, 255, 255), 1)
            
            # Mostrar
            cv2.imshow('Jarvis - Reconocimiento Facial', frame)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        self.cerrar_camara()
    
    def cerrar_camara(self):
        if self.video_capture:
            self.video_capture.release()
        cv2.destroyAllWindows()
    
    def detectar_una_vez(self):
        """Detecta una sola vez (para foto al detectar movimiento)"""
        if not self.video_capture:
            self.iniciar_camara()
        
        ret, frame = self.video_capture.read()
        if ret:
            # Guardar foto
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            ruta = f"detectado_{timestamp}.jpg"
            cv2.imwrite(ruta, frame)
            return ruta
        return None


def integrar_con_friday():
    """Función que se llama cuando se detecta una cara"""
    def on_saludo(nombre):
        print(f"👋 Hola {nombre}!")
        # Enviar a Friday para que hable
        try:
            import paho.mqtt.client as mqtt
            client = mqtt.Client()
            client.connect("localhost", 1883, 5)
            client.publish("friday/respuesta", json.dumps({
                "hablar": f"Hola {nombre}, bienvenido"
            }))
            client.disconnect()
        except:
            pass
    
    return on_saludo


if __name__ == "__main__":
    print("=" * 50)
    print("🔍 PRUEBA DE RECONOCIMIENTO FACIAL")
    print("=" * 50)
    print("\n📸 Instrucciones:")
    print("1. Crea la carpeta 'known_faces/'")
    print("2. Añade fotos tuyas con el formato: tunombre.jpg")
    print("3. Asegúrate que se vea bien tu cara")
    print("\n🚀 Iniciando...")
    
    rf = ReconocimientoFacial()
    
    if not rf.known_face_names:
        print("\n⚠️ No hay caras conocidas")
        print("   Añade fotos en la carpeta 'known_faces/' y vuelve a ejecutar")
        print("   Creando carpeta...")
        Path("known_faces").mkdir(exist_ok=True)
        print("   ✅ Carpeta creada. Añade tus fotos y ejecuta de nuevo")
    else:
        rf.iniciar_camara()
        rf.detectar_caras(on_saludo=lambda n: print(f"👋 Hola {n}!"))