# LISTA DE COMPRA PARA JARVIS + FRIDAY

## 🍓 Para Jarvis (Raspberry Pi) - Coste total: 50-90€

### Opción Económica (~50-60€)
| Componente |       Modelo          | Precio | Dónde  |
|------------|-----------------------|--------|--------|
| Placa      | Raspberry Pi Zero 2 W | 15-20€ | Amazon |
| Fuente     | Micro-USB 5V/2.5A     | 8-10€  | Amazon |
| MicroSD    | 32GB clase 10         | 7-10€  | Amazon |
| Cable OTG  | USB Micro a USB hembra| 3-5€   | Amazon |
| Micrófono  | USB mini genérico     | 10-15€ | Amazon |

### Opción Recomendada (~70-85€)
| Componente|               Modelo         | Precio | Dónde  |
|-----------|------------------------------|--------|--------|
| Placa     | Raspberry Pi 4 4GB           | 55-65€ | Amazon |
| Fuente    | USB-C 5V/3A oficial          | 10-12€ | Amazon |
| MicroSD   | 32GB A1 (Samsung/SanDisk)    | 8-10€  | Amazon |
| Carcasa   | Con ventilador PWM           | 8-12€  | Amazon |
| Micrófono | USB mini o ReSpeaker         | 10-25€ | Amazon |

### Opción con Kit Completo (~80-90€)
- **GeeekPi Raspberry Pi 4 4GB Starter Kit** (Amazon)
- Incluye: Placa, fuente, carcasa con ventilador, disipadores, SD 32GB

---

## 💻 Para Friday (PC existente) - Coste: 0€

Ya tienes el PC con RX 580. Solo necesitas software gratuito:
- Python 3.10+
- Ollama (IA local)
- Whisper (voz a texto)
- Mosquitto (MQTT)

---

## 📸 Opcional - Cámara y Pantalla

### Para detección de movimiento con pantalla (~40-65€ extra)

| Componente        | Modelo                | Precio | Nota                     |
|-------------------|-----------------------|--------|--------------------------|
| Cámara            | Cámara oficial RPi    | 25-30€ | Mejor integración        |
| Webcam            | Webcam USB genérica   | 15-20€ | Alternativa más barata   |
| Pantalla pequeña  | LCD 3.5" GPIO         | 25-35€ | Muestra estado de Jarvis |
| Pantalla táctil   | 5" HDMI táctil        | 40-55€ | Interfaz interactiva     |

### Sensor PIR alternativo (más barato que cámara)
- Sensor HC-SR501: 3-5€
- Detecta movimiento sin cámara, enciende pantalla

---

## 🛒 Tiendas recomendadas (España)

| Tienda    | Web        | Envío    |
|-----------|------------|----------|
| Amazon    | amazon.es  | 24-48h   |
| RaspiPC   | raspipc.es | 2-4 días |
| Kubii     | kubii.es   | 2-4 días |


## ✅ Lista de verificación de compra

### Imprescindible ahora:
- [ ] Raspberry Pi (Zero 2 W o Pi 4)
- [ ] Fuente de alimentación
- [ ] Tarjeta MicroSD
- [ ] Micrófono USB
- [ ] Altavoz USB o jack

### Para más adelante:
- [ ] Carcasa con ventilador (si no vino con kit)
- [ ] Cámara o Sensor PIR
- [ ] Pantalla adicional

### Ya lo tienes:
- [x] PC con Windows 11
- [x] GPU RX 580
- [x] Altavoces del PC (para pruebas iniciales)

---

## 📝 Notas importantes

1. **No compres nada hasta que el software funcione en tu PC**
2. **La Raspberry Pi Zero 2 W funciona pero es más lenta** que la Pi 4
3. **La Pi 4 necesita ventilador** si va a estar 24/7 procesando
4. **El micrófono USB más barato funciona** (no necesitas nada caro)
5. **Para la cámara**: con sensor PIR de 3€ es suficiente para detectar movimiento

---

## 🚀 Orden de compra recomendado

1. **Primero:** Prueba todo el software en tu PC (gastos 0€)
2. **Segundo:** Compra la Raspberry Pi + accesorios básicos (50-85€)
3. **Tercero:** Si funciona, añade cámara o sensor PIR (3-30€)
4. **Cuarto:** Si quieres más bling, añade pantalla (25-55€)