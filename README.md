# Eksamensprojekt – 3. semester (EasyBox)

EasyBox er en køleboks til insulin. ESP32 #1 måler temperaturen og alarmerer, hvis den er uden for 2 til 8 °C. ESP32 #2 åbner og lukker låget med en IR-sensor og en servo. Begge sender data til en lokal server på en Raspberry Pi, som gemmer dem i PostgreSQL og viser dem på en hjemmeside.

| Mappe | Del | Ansvarlig |
|---|---|---|
| `esp32-1/` | ESP32 #1: temperatur, OLED og alarm (USB til serveren) | Matt |
| `esp32-2/` | ESP32 #2: låg med IR-sensor og servo (MQTT over Wifi) | Emre |
| `server-rpi/` | Lokal server (Raspberry Pi 4): opsamlere, database og hjemmeside | Lukas |
| `backup-rpi-mini/` | Backup (Raspberry Pi Zero 2 W) | Lukas |

Hver mappe har sin egen README, der
