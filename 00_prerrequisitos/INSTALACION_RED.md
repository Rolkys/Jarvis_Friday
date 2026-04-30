# Configuración de Red para Jarvis + Friday

## Topología Recomendada
┌─────────────┐
│ ROUTER      │
│ 192.168.1.1 │
└──────┬──────┘
       │
┌──────┴──────┐
│             │
▼             ▼
┌───────┐ ┌───────┐
│ RPi   │ │ PC    │
│.1.100 │ │ .1.10 │
└───────┘ └───────┘


## 1. Configurar IP Fija en RPi

```bash
sudo nano /etc/dhcpcd.conf

# Añadir:
interface wlan0
static ip_address=192.168.1.100/24
static routers=192.168.1.1
static domain_name_servers=8.8.8.8

2. Configurar IP Fija en Windows

    Configuración → Red e Internet → Ethernet

    Propiedades → TCP/IPv4

    IP: 192.168.1.10

    Máscara: 255.255.255.0

    Puerta: 192.168.1.1

3. Probar Conexión
bash

# Desde RPi
ping 192.168.1.10

# Desde PC
ping 192.168.1.100

4. Configurar MQTT

En la RPi (broker):
bash

sudo nano /etc/mosquitto/mosquitto.conf

# Añadir:
listener 1883 0.0.0.0
allow_anonymous true

En el PC (cliente):
yaml

# config.yaml
mqtt_broker: 192.168.1.100
mqtt_port: 1883

5. Wake-on-LAN (Encender PC remotamente)
En el PC (Windows):

    BIOS → Activar Wake-on-LAN

    Administrador de dispositivos → Tarjeta de red → Propiedades

        Wake on Magic Packet → Activado

        Wake on Pattern Match → Activado

Obtener MAC:
powershell

ipconfig /all | findstr "Dirección física"

En la RPi probar:
bash

sudo apt install wakeonlan
wakeonlan AA:BB:CC:DD:EE:FF