#!/usr/bin/env python3
"""
Prueba de micrófono y audio en Raspberry Pi
"""

import pyaudio
import wave
import time
import sys

print("=" * 50)
print("🎤 PRUEBA DE MICRÓFONO")
print("=" * 50)

# 1. Listar dispositivos de audio
print("\n1️⃣ Dispositivos de audio disponibles:")

try:
    p = pyaudio.PyAudio()
    
    dispositivos = []
    for i in range(p.get_device_count()):
        info = p.get_device_info_by_index(i)
        if info['maxInputChannels'] > 0:
            dispositivos.append((i, info['name']))
            print(f"   [{i}] {info['name']}")
    
    if not dispositivos:
        print("   ❌ No se encontraron micrófonos")
        print("\n   Soluciones:")
        print("   1. Conecta un micrófono USB")
        print("   2. En Raspberry Pi, ejecuta: arecord -l")
        print("   3. Verifica que el micrófono funciona en otro dispositivo")
        sys.exit(1)
        
    print(f"\n✅ Encontrados {len(dispositivos)} micrófono(s)")
    
except Exception as e:
    print(f"❌ Error al listar dispositivos: {e}")
    sys.exit(1)

# 2. Seleccionar dispositivo
print("\n2️⃣ Selecciona un dispositivo (0 para el primero):")
try:
    seleccion = input("> ").strip()
    dispositivo_idx = int(seleccion) if seleccion else 0
except:
    dispositivo_idx = 0

# 3. Probar grabación
print(f"\n3️⃣ Probando grabación con dispositivo {dispositivo_idx}...")
print("   Habla durante 5 segundos...")

try:
    FORMATO = pyaudio.paInt16
    CANALES = 1
    TASA = 16000
    CHUNK = 1024
    SEGUNDOS = 5
    
    stream = p.open(
        format=FORMATO,
        channels=CANALES,
        rate=TASA,
        input=True,
        input_device_index=dispositivo_idx,
        frames_per_buffer=CHUNK
    )
    
    print("🎙️ GRABANDO... (habla ahora)")
    
    frames = []
    for _ in range(0, int(TASA / CHUNK * SEGUNDOS)):
        data = stream.read(CHUNK)
        frames.append(data)
    
    print("✅ Grabación completada")
    
    stream.stop_stream()
    stream.close()
    p.terminate()
    
    # 4. Guardar y reproducir
    print("\n4️⃣ Guardando audio en 'grabacion_prueba.wav'...")
    
    with wave.open("grabacion_prueba.wav", 'wb') as wf:
        wf.setnchannels(CANALES)
        wf.setsampwidth(p.get_sample_size(FORMATO))
        wf.setframerate(TASA)
        wf.writeframes(b''.join(frames))
    
    print("✅ Archivo guardado")
    
    # 5. Reproducir (opcional)
    print("\n5️⃣ ¿Quieres reproducir la grabación? (s/n)")
    respuesta = input("> ").strip().lower()
    
    if respuesta == "s":
        print("🔊 Reproduciendo...")
        try:
            import subprocess
            if sys.platform == "win32":
                subprocess.run(["start", "grabacion_prueba.wav"], shell=True)
            else:
                subprocess.run(["aplay", "grabacion_prueba.wav"])
        except:
            print("   Abre el archivo 'grabacion_prueba.wav' manualmente")
    
    print("\n✅ Prueba de micrófono completada con éxito")
    
except Exception as e:
    print(f"❌ Error durante la grabación: {e}")
    print("\n   Posibles problemas:")
    print("   1. El micrófono no está correctamente conectado")
    print("   2. En Raspberry Pi, ejecuta: sudo apt install portaudio19-dev")
    print("   3. Verifica los permisos: sudo usermod -a -G audio pi")
    
# 4. Verificar nivel de audio
print("\n" + "=" * 50)
print("📊 PRUEBA DE NIVEL DE AUDIO")
print("=" * 50)
print("Habla para ver el nivel de audio (presiona Ctrl+C para salir)")
print()

try:
    p = pyaudio.PyAudio()
    stream = p.open(
        format=pyaudio.paInt16,
        channels=1,
        rate=16000,
        input=True,
        input_device_index=dispositivo_idx,
        frames_per_buffer=1024
    )
    
    try:
        while True:
            data = stream.read(1024)
            # Calcular nivel de volumen
            nivel = max(abs(int.from_bytes(data[i:i+2], 'little', signed=True)) 
                       for i in range(0, len(data), 2))
            
            # Mostrar barra
            barras = min(int(nivel / 500), 40)
            barra = "█" * barras + "░" * (40 - barras)
            
            if nivel > 5000:
                print(f"\r🔊 {barra} {nivel}", end="")
            elif nivel > 1000:
                print(f"\r🎤 {barra} {nivel}", end="")
            else:
                print(f"\r🔇 {barra} {nivel}", end="")
                
            time.sleep(0.05)
            
    except KeyboardInterrupt:
        print("\n\n✅ Prueba finalizada")
        
    stream.stop_stream()
    stream.close()
    p.terminate()
    
except Exception as e:
    print(f"Error en prueba de nivel: {e}")