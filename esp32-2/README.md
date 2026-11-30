# ESP32 #2 – Emre

Låg-enheden i EasyBox. ESP32 #2 åbner låget med servoen, når IR-strålen foran kassen brydes, og lukker det igen, når strålen har været hel i 5 sekunder.

Hver gang låget åbner eller lukker, sendes "Låg åbnet" eller "Låg lukket" med MQTT over Wifi til lokalserveren. Kan serveren ikke nås, virker låget stadig, men hændelsen bliver ikke sendt.

## Filer

| Fil | Hvad den gør | Køres på |
|-----|--------------|----------|
| `main.py` | Læser IR-sensoren, styrer servoen og sender låghændelser med MQTT | ESP32 |
| `logik.py` | Lågets logik uden hardware: `skal_lukke()` og `låg_besked()` | ESP32 og PC |
| `test_logik.py` | 7 pytest-tests af `logik.py` | PC |

## Sådan køres koden

1. Gem `main.py` og `logik.py` på ESP32'en i Thonny.
2. Lav `secrets.py` på ESP32'en med `WIFI_PASSWORD` og `MQTT_PASSWORD`. Filen står i `.gitignore` og ligger ikke på GitHub.
3. `main.py` starter automatisk, når ESP32'en tændes.

## Tests og kodestil

Kør fra roden af repoet:

```bash
pip install pytest flake8
python -m pytest -v esp32-2
flake8 esp32-2
```

## Pinout

| GPIO | Funktion |
|------|----------|
| 27 | IR-modtager (`Pin.PULL_UP`: 1 = hel stråle, 0 = brudt) |
| 13 | Servomotor (PWM 50 Hz) |
| 34 | Ikke i brug (spændingsdeleren til batteriet sidder på printet) |

## Værdier, der kan justeres

| Konstant | Fil | Værdi |
|----------|-----|-------|
| `SSID` / `BROKER` | `main.py` | `EasyBox-IoT` / `192.168.20.10` |
| `SERVO_LUKKET` / `SERVO_ÅBEN` | `main.py` | 6554 / 4100 |
| `LUK_EFTER_MS` | `logik.py` | 5000 ms |

## Kodekvalitet – hvor ses det?

| Krav | Hvor |
|------|------|
| Læsbarhed og dokumentation | Korte funktioner, danske navne, docstrings og denne README |
| Standarder | PEP 8, tjekket med `flake8` (max-line-length 99 i `.flake8`) |
| Testbarhed og genanvendelighed | `logik.py` er adskilt fra hardware og bruges af både `main.py` og testene |
| Vedligeholdelse | Konstanterne står øverst i filerne |
| Robusthed | `try/except` om MQTT, og servoen drejer før afsendelsen, så låget virker uden netværk |
| Effektivitet | Ingen `time.sleep()` i hovedløkken, kun `time.ticks_ms()` |
| Sikkerhed | Passwords i `secrets.py`, og MQTT-brokeren kræver login |
| Regex | Serveren tjekker beskederne med regex i `server-rpi/opsamler/mqtt_opsamler.py` |
| Git | Ændringer laves på en branch og merges med en pull request efter kode-review |
