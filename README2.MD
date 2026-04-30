## ⚠️ IMPORTANTE - CONFIGURACIÓN DE IP Y MAC ANTES DE EMPEZAR

Antes de ejecutar cualquier cosa, tienes que cambiar las IPs y MACs en los siguientes archivos.

### 🔧 ¿Qué tienes que cambiar?

| Dato             | Dónde encontrarlo                    | Ejemplo             |
|------------------|--------------------------------------|---------------------|
| **MAC del PC**   | `ipconfig /all` → "Dirección física" | `AA:BB:CC:DD:EE:FF` |
| **IP del PC**    | `ipconfig` → "IPv4"                  | `192.168.1.10`      |
| **IP de la RPi** | La que elijas (fija)                 | `192.168.1.100`     |

### 📁 Archivos donde cambiar IP y MAC

#### En la Raspberry Pi (Jarvis):

| Archivo                       | Línea     | Cambiar                           |
|-------------------------------|-----------|-----------------------------------|
| `01_jarvis_rpi/config.yaml`   | `pc_mac:` | Tu MAC                            |
| `01_jarvis_rpi/config.yaml`   | `pc_ip:`  | IP de tu PC                       |
| `01_jarvis_rpi/jarvis.py`     | Línea 90  | `pc_mac` (si no usas config.yaml) |

#### En el PC (Friday):

| Archivo                       | Línea             | Cambiar |
|-------------------------------|-------------------|-----------------------------------|
| `02_friday_pc/config.yaml`    | `pc_mac:`         | Tu MAC                            |
| `02_friday_pc/config.yaml`    | `mqtt_broker:`    | IP de la RPi (cuando la tengas)   |
| `02_friday_pc/friday.py`      | Línea 180         | `pc_mac` (si no usas config.yaml) |

#### En la configuración de red:

| Archivo                                | Cambiar                          |
|----------------------------------------|----------------------------------|
| `00_prerrequisitos/INSTALACION_RED.md` | Las IPs de ejemplo por las tuyas |

### 🔍 Cómo obtener tu MAC e IP en Windows

Abre **PowerShell** y ejecuta:

```powershell
# Ver MAC (Dirección física)
ipconfig /all | findstr "Dirección física"

# Ver IP
ipconfig | findstr "IPv4"