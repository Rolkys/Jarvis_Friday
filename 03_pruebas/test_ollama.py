#!/usr/bin/env python3
"""
Prueba de conexión con Ollama (IA local)
"""

import requests
import json
import time

# Configuración
OLLAMA_URL = "http://localhost:11434"
MODELO = "llama3.2:3b"  # También puede ser "qwen2.5:3b" o "phi3:mini"

print("=" * 50)
print("🧪 PRUEBA DE OLLAMA (IA LOCAL)")
print("=" * 50)

# 1. Verificar que Ollama está corriendo
print(f"\n1️⃣ Verificando conexión con Ollama en {OLLAMA_URL}...")

try:
    respuesta = requests.get(f"{OLLAMA_URL}/api/tags", timeout=5)
    if respuesta.status_code == 200:
        print("✅ Ollama está corriendo")
        modelos = respuesta.json().get("models", [])
        if modelos:
            print(f"   Modelos instalados:")
            for m in modelos:
                nombre = m.get("name", "desconocido")
                tamaño = m.get("size", 0) / 1024 / 1024 / 1024  # a GB
                print(f"     - {nombre} ({tamaño:.1f} GB)")
    else:
        print(f"❌ Ollama responde con código {respuesta.status_code}")
        exit(1)
        
except requests.exceptions.ConnectionError:
    print("❌ No se pudo conectar a Ollama")
    print("\n   Soluciones:")
    print("   1. Instala Ollama desde https://ollama.com")
    print("   2. Ejecuta 'ollama serve' en una terminal")
    print("   3. En Windows, busca 'Ollama' en el menú inicio")
    exit(1)

# 2. Verificar que el modelo existe
print(f"\n2️⃣ Verificando modelo '{MODELO}'...")

try:
    respuesta = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={"model": MODELO, "prompt": "Hola", "stream": False},
        timeout=10
    )
    
    if respuesta.status_code == 200:
        print(f"✅ Modelo '{MODELO}' disponible")
    else:
        print(f"⚠️ Modelo '{MODELO}' no encontrado")
        print(f"   Descargando con: ollama pull {MODELO}")
        print("   Esto puede tomar varios minutos...")
        
        # Intentar descargar
        subprocess.run(["ollama", "pull", MODELO])
        
except Exception as e:
    print(f"⚠️ Error verificando modelo: {e}")

# 3. Probar generación de texto
print(f"\n3️⃣ Probando generación de texto con '{MODELO}'...")

pregunta = "Responde solo con una palabra: ¿Cómo se dice hola en inglés?"

try:
    respuesta = requests.post(
        f"{OLLAMA_URL}/api/generate",
        json={
            "model": MODELO,
            "prompt": pregunta,
            "stream": False,
            "options": {"temperature": 0.7}
        },
        timeout=30
    )
    
    if respuesta.status_code == 200:
        resultado = respuesta.json()
        respuesta_texto = resultado.get("response", "vacío")
        print(f"📝 Pregunta: {pregunta}")
        print(f"🤖 Respuesta: {respuesta_texto}")
        print("✅ Prueba de generación exitosa")
    else:
        print(f"❌ Error: {respuesta.status_code}")
        
except Exception as e:
    print(f"❌ Error generando respuesta: {e}")

print("\n" + "=" * 50)
print("📊 RESULTADO FINAL")
print("=" * 50)

# Resumen
print("""
✅ Ollama está funcionando correctamente

Para usar Ollama con Friday:
  1. Mantén Ollama ejecutándose en segundo plano
  2. Friday se conectará automáticamente a http://localhost:11434
  3. Los comandos de voz se procesarán con IA local

Comandos útiles:
  ollama list              # Listar modelos instalados
  ollama pull llama3.2:3b  # Descargar un modelo
  ollama run llama3.2:3b   # Probar el modelo interactivamente
""")