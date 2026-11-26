# ESP32 #1 (Matt)

EasyBox, den kablede enhed. ESP32 #1 sidder i boksen med insulinen og gør fem ting:

1. Måler temperaturen med LMT87 (kalibreret i vandbad) og sit eget batteri.
2. Modtager batteri og evt. temperatur fra ESP32 #2 over ESP-NOW (fx `BAT:85` eller `BAT:85;TEMP:5.2`). Slået fra med `ESPNOW_AKTIV = False`, se "Kendt begrænsning".
3. Viser begge enheders temperatur og batteri samt en status på OLED'en.
4. Tænder motor og buzzer, når en temperatur er uden for 2 til 8 °C (`ALARM_AKTIV = True`).
5. Sender sin temperatur som ét tal pr. linje over USB til serverens `uart_opsamler.py`.

## Filer

| Fil | Hvad den gør | Køres på |
|-----|--------------|----------|
| `beregninger.py` | Rene funktioner uden `import machine`: `temp_fra_mv()`, `bat_procent()`, `vurder()`, `laes_besked()` | ESP32 og PC |
| `main.py` | Læser ADC, modtager ESP-NOW, styrer OLED, motor og buzzer, skriver til USB | ESP32 |
| `test_beregninger.py` | pytest-tests af `beregninger.py` (17 tests) | PC |

## Sådan køres koden

**På ESP32 #1 (Thonny):** Gem `beregninger.py` og `main.py` på MicroPython-enheden. `ssd1306.py` skal ligge på enheden.
`main.py` starter automatisk, når ESP32'en tændes.

**Tests på PC'en:** Vælg *Local Python 3* i Thonny, åbn `test_beregninger.py` og tryk F5, eller kør `python -m pytest -v`.

## Pinout

| GPIO | Funktion | Bemærkning |
|------|----------|------------|
| 34 | LMT87 | ADC1, `ATTN_11DB`, deler 15 kΩ / 100 kΩ |
| 35 | Batterimåling | ADC1, `ATTN_11DB`, deler 2 x 10 kΩ |
| 25 | Vibrationsmotor | Q1 |
| 26 | Buzzer | Q2, PWM 2 kHz |
| 21 / 22 | OLED SDA / SCL | I2C, SSD1306 128 x 64 |

## Kalibrering af LMT87

Målt i vandbad mod et grilltermometer den 26. november 2026 (4 punkter fra ca. 5 til 22 °C):
`T_rigtig = 1,133 x T_lmt87 - 3,23 °C`, største rest 0,50 °C. Konstanterne `KAL_A` og `KAL_B` står i `beregninger.py`.

## Kendt begrænsning: ESP-NOW på batteri

Med `ESPNOW_AKTIV = True` virker ESP32 #1 på USB, men på batteri genstarter den, hver gang radioen tænder.

- **Målt:** MT3608 giver 5,085 V uden ESP32. Med ESP32 og radio tændt falder 5V-benet til 3,6 til 3,8 V (samme som batteriet), og ESP32'ens brownout-beskyttelse genstarter chippen. Uden radio kører den stabilt på batteri.
- **Årsag (Espressif, ESP32 Series Datasheet):** uden radio bruger ESP32 30 til 68 mA (Table 4-2, Section 4.3.1). Med radio bruger den 95 til 100 mA ved modtagelse og op til 240 mA ved afsendelse (Table 5-4, Section 5.4). Forsyningen bør kunne levere mindst 500 mA (Section 2.5.3 og Table 5-2).
- **Prøvet uden effekt:** MT3608 hævet til 5,165 V, 5 s pause før radioen tænder, og brownout-genstart slået fra i software.
- **Løsning:** en elektrolytkondensator på 470 µF (16 V) mellem 5V og GND tæt på ESP32, som på ESP32 #2, eller forsyning via USB fra en powerbank. Derefter sættes `ESPNOW_AKTIV = True`.

## Checkliste: hvor ses det i koden?

| Teorielement | Hvor |
|--------------|------|
| Funktionalitet | `main.py`: måler, viser, alarmerer og sender til serveren |
| Læsbarhed | Korte funktioner med ét job, danske navne |
| Dokumentation | Docstring på hver fil og funktion, denne README |
| Overholdelse af standarder | PEP 8, max linjelængde 99 |
| Genanvendelighed | `beregninger.py` kan bruges uden hardware |
| Vedligeholdelse | Alle konstanter (GPIO, kalibrering, tider) står øverst i filerne |
| Robusthed | Sensorfejl (stik faldet af) giver `None` og "SENSORFEJL" i stedet for en forkert temperatur. Ugyldige ESP-NOW-beskeder afvises |
| Testbarhed | Hardware (`main.py`) og beregninger (`beregninger.py`) er adskilt |
| Effektivitet | Med ESP-NOW venter og lytter `esp.recv()` på samme tid. Temperaturen sendes kun hvert minut |
| Skalerbarhed | Beskedformatet kan udvides med `;` |
| Sikkerhed | `laes_besked()` tjekker beskeden med regex, før den bruges |
| pytest / assert | `test_beregninger.py` |
| Regex | `^`, `$`, `BAT:` (atoms), `\d` (klasse), `+ ? *` (quantifiers), `( )` (gruppering) |
