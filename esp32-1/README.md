# ESP32 #1 – Matt

Den kablede enhed i EasyBox. ESP32 #1 sidder på siden af boksen, og kun temperaturføleren (LMT87) er inde ved insulinen på et kabel.

ESP32 #1 måler temperaturen og sit batteri, viser dem på OLED'en og tænder motor og buzzer, når temperaturen er uden for 2 til 8 °C. Hvert minut sender den temperaturen over USB til serverens `uart_opsamler.py` som ét tal med én decimal, fx `5.2`.

## Filer

| Fil | Hvad den gør | Køres på |
|-----|--------------|----------|
| `main.py` | Læser ADC, styrer OLED, motor og buzzer og skriver til USB | ESP32 |
| `beregninger.py` | Beregninger uden hardware: `temp_fra_mv()`, `bat_procent()`, `vurder()` | ESP32 og PC |
| `ssd1306.py` | Driver til OLED-skærmen | ESP32 |
| `test_beregninger.py` | 7 pytest-tests af `beregninger.py` | PC |

## Sådan køres koden

1. Gem `main.py` og `beregninger.py` på ESP32'en i Thonny, og læg `ssd1306.py` i `/lib`.
2. `main.py` starter automatisk, når ESP32'en tændes.

## Tests og kodestil

Kør fra roden af repoet:

```bash
pip install pytest flake8
python -m pytest -v esp32-1
flake8 esp32-1
```

## Pinout

| GPIO | Funktion |
|------|----------|
| 34 | LMT87 (deler 15 kΩ / 100 kΩ) |
| 35 | Batterimåling (deler 2 × 10 kΩ) |
| 25 | Vibrationsmotor via Q1 |
| 26 | Buzzer via Q2 (PWM 2 kHz) |
| 21 / 22 | OLED SDA / SCL (I2C) |

## Værdier, der kan justeres

| Konstant | Fil | Værdi |
|----------|-----|-------|
| `ALARM_AKTIV` | `main.py` | `True`. Sæt til `False` under test, så alarmen kun vises på OLED'en |
| `OPDATER_MS` / `SEND_MS` | `main.py` | 2000 ms (måling) / 60000 ms (afsendelse) |
| `KAL_A` / `KAL_B` | `beregninger.py` | 1,133 / −3,23 °C (kalibreret i vandbad 26. nov. 2026) |
| `TEMP_MIN` / `TEMP_MAX` | `beregninger.py` | 2,0 / 8,0 °C |

## Hvorfor ingen radio?

ESP-NOW er fjernet, fordi ESP32 #2 sender direkte til serveren med MQTT. Samtidig genstartede ESP32 #1 på batteri, hver gang radioen tændte, fordi 5 V faldt under brownout-grænsen (se rapportens afsnit 5.3).

## Kodekvalitet – hvor ses det?

| Krav | Hvor |
|------|------|
| Læsbarhed og dokumentation | Korte funktioner, danske navne, docstrings og denne README |
| Standarder | PEP 8, tjekket med `flake8` (max-line-length 99 i `.flake8`) |
| Testbarhed og genanvendelighed | `beregninger.py` er adskilt fra hardware og testes på PC'en |
| Vedligeholdelse | Konstanterne står øverst i filerne |
| Robusthed | Sensorfejl giver "SENSORFEJL" i stedet for en forkert temperatur, og batteriprocenten holdes mellem 0 og 100 |
| Effektivitet | Temperaturen måles hvert 2. sekund, men sendes kun hvert minut, og radioen er slukket |
| Sikkerhed | Ingen Wifi og ingen kodeord på enheden. Serveren tjekker hver linje med regex |
| Regex | `uart_opsamler.py` på serveren tjekker temperaturen med `[+-]?\d{1,2}\.\d` |
