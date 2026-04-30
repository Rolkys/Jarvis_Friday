#!/usr/bin/env python3
"""
Prueba de Whisper (voz a texto)
"""

import whisper
import time
import os

print("=" * 50)
print("🧪 PRUEBA DE WHISPER (Voz a Texto)")
print("=" * 50)

# 1. Cargar modelo
print("\n1️⃣ Cargando modelo Whisper...")
print("   (Esto puede tardar unos segundos la primera vez)")

inicio = time.time()

try:
    # Modelos disponibles: "tiny", "base", "small", "medium", "large"
    # "tiny" es el más rápido, "base" es un buen equilibrio
    modelo = whisper.load_model("base")
    print(f"✅ Modelo 'base' cargado en {time.time() - inicio:.1f} segundos")
except Exception as e:
    print(f"❌ Error cargando modelo: {e}")
    exit(1)

# 2. Probar con archivo de audio (si existe)
print("\n2️⃣ Buscando archivo de prueba...")

# Crear un archivo de prueba si no existe
archivo_prueba = "test_audio.wav"

if not os.path.exists(archivo_prueba):
    print("⚠️ No se encontró archivo de prueba")
    print("   Creando instrucciones para grabar uno...")
    print("\n   Para grabar un audio de prueba:")
    print("   En Windows con PowerShell:")
    print('    powershell -c "Add-Type -AssemblyName System.speech; $speak = New-Object System.Speech.Synthesis.SpeechSynthesizer; $speak.Speak(\'Hola esto es una prueba\")')
    print("   O graba con la grabadora de voz de Windows")
    print("   Guarda el archivo como 'test_audio.wav' en esta carpeta")
    print("\n   O usa un archivo existente:") 
    print("   Prueba con un archivo .wav que tengas")
else:
    print(f"✅ Encontrado archivo: {archivo_prueba}")
    
    # Transcribir
    print("\n3️⃣ Transcribiendo audio...")
    inicio = time.time()
    
    try:
        resultado = modelo.transcribe(archivo_prueba, language="es")
        tiempo_transcripcion = time.time() - inicio
        
        texto = resultado["text"].strip()
        
        print(f"✅ Transcripción completada en {tiempo_transcripcion:.1f} segundos")
        print(f"\n📝 Texto reconocido:")
        print(f"   \"{texto}\"")
        
        if texto:
            print("\n✅ Whisper funciona correctamente")
        else:
            print("\n⚠️ No se reconoció texto en el audio")
            print("   Asegúrate que el audio contiene voz clara")
            
    except Exception as e:
        print(f"❌ Error transcribiendo: {e}")

# 3. Probar con micrófono en vivo (opcional)
print("\n" + "=" * 50)
print("🎤 PRUEBA CON MICRÓFONO EN VIVO")
print("=" * 50)

try:
    import pyaudio
    import wave
    import tempfile
    
    print("\n¿Quieres probar el micrófono en vivo? (s/n)")
    respuesta = input("> ").strip().lower()
    
    if respuesta == "s":
        print("\n🎙️ Grabando 3 segundos de audio...")
        
        # Configurar grabación
        pa = pyaudio.PyAudio()
        stream = pa.open(
            format=pyaudio.paInt16,
            channels=1,
            rate=16000,
            input=True,
            frames_per_buffer=1024
        )
        
        frames = []
        for _ in range(0, int(16000 / 1024 * 3)):
            data = stream.read(1024)
            frames.append(data)
            
        stream.stop_stream()
        stream.close()
        pa.terminate()
        
        # Guardar temporal
        with tempfile.NamedTemporaryFile(suffix=".wav", delete=False) as f:
            with wave.open(f.name, 'wb') as wf:
                wf.setnchannels(1)
                wf.setsampwidth(pa.get_sample_size(pyaudio.paInt16))
                wf.setframerate(16000)
                wf.writeframes(b''.join(frames))
            archivo_temp = f.name
            
        print("🎙️ Grabación completada, transcribiendo...")
        
        # Transcribir
        resultado = modelo.transcribe(archivo_temp, language="es")
        texto = resultado["text"].strip()
        
        os.unlink(archivo_temp)
        
        if texto:
            print(f"\n📝 Dijiste: \"{texto}\"")
        else:
            print("\n⚠️ No se detectó voz. ¿Hablaste con claridad?")
            
except ImportError:
    print("\n⚠️ PyAudio no instalado para probar micrófono en vivo")
    print("   Instala con: pip install pyaudio")
except Exception as e:
    print(f"\n⚠️ Error: {e}")

print("\n" + "=" * 50)
print("✅ Prueba de Whisper completada")
print("=" * 50)