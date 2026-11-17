# ESP32 #2 – Emre

EasyBox – låg-enheden. ESP32 #2 sidder i låget på køleboksen til insulin. Den gør tre ting:

1. Åbner låget med servoen, når IR-strålen foran kassen brydes.
2. Lukker låget igen, når strålen har været hel i 5 sekunder.
3. Måler batteriet og sender niveauet i procent til ESP32 #1 over ESP-NOW (fx `BAT:85`).

## Filer

| Fil | Hvad den gør | Køres på |
|-----|--------------|----------|
| `beregninger.py` | Rene funktioner uden `import machine`: `adc_til_volt()`, `volt_til_procent()`, `lav_besked()`, `tjek_besked()` | ESP32 og PC |
| `main.py` | Læser ADC, IR og styrer servo, sender med ESP-NOW | ESP32 |
| `test_beregninger.py` | pytest-tests af `beregninger.py` | PC |

## Sådan køres koden

**På ESP32 #2 (Thonny):** Gem `beregninger.py` og `main.py` på MicroPython-enheden.
`main.py` starter automatisk, når ESP32'en tændes.

**Tests på PC'en (Thonny):** Vælg *Local Python 3* nederst til højre, åbn `test_beregninger.py` fra PC'en og tryk F5.

**Eller i en terminal:**

```bash
pip install pytest
```

```bash
pytest -v
```

## Pinout

| GPIO | Funktion | Bemærkning |
|------|----------|------------|
| 34 | Batterimåling | ADC1, `ATTN_11DB`. ADC2 virker ikke, når ESP-NOW er aktiv |
| 27 | IR-modtager | `Pin.PULL_UP`. 1 = hel stråle, 0 = brudt |
| 13 | Servomotor | PWM 50 Hz, `duty_u16` |

## Checkliste – hvor ses det i koden?

| Teorielement | Hvor |
|--------------|------|
| Funktionalitet | `main.py`: låget åbner ved brudt stråle, batteriniveau sendes hvert minut |
| Læsbarhed | Korte funktioner med ét job, danske navne, kommentarer ved hver del |
| Dokumentation | Docstring på hver funktion og fil, denne README |
| Overholdelse af standarder | PEP 8 (`snake_case`, `STORE_BOGSTAVER`), tjekket med `flake8` |
| Genanvendelighed | `beregninger.py` kan genbruges på ESP32 #1 (fx `tjek_besked()`) |
| Vedligeholdelse | Alle konstanter (GPIO, kalibrering, tider) står øverst i filerne |
| Robusthed | `try/except` om ESP-NOW-afsendelse, procent begrænses til 0–100 |
| Testbarhed | Hardware (`main.py`) og beregninger (`beregninger.py`) er adskilt |
| Effektivitet | Ingen `time.sleep()` – `time.ticks_ms()` / `ticks_diff()` i hovedløkken |
| Skalerbarhed | Beskedformat `NAVN:værdi` kan udvides med `;` (fx `BAT:85;IR:1`) |
| Sikkerhed | `tjek_besked()` kontrollerer beskeden, før den sendes |
| pytest / assert | `test_beregninger.py` (16 tests) |
| Git / pull requests | Ændringer på en branch og merge med pull request, se nedenfor |
| Kode reviews | Review og godkendelse i hver pull request på GitHub |
| Regex: atoms, sets, klasser | `^`, `$`, `BAT:` (atoms), `\d` (klasse, samme som sættet `[0-9]`) |
| Regex: quantifiers | `+` |
| Regex: gruppering | `(\d+)` hentes ud med `group(1)` |

## Git-arbejdsgang

1. Ændringer laves på en branch, fx `esp32-2-kode`, ikke direkte på `main`.
2. Ændringen lægges ind med en pull request på GitHub.
3. Et andet gruppemedlem laver kode-review under **Files changed** og godkender.
4. Pull requesten merges ind i `main`.

## Værdier, der kan justeres

| Konstant | Fil | Værdi |
|----------|-----|-------|
| `SERVO_LUKKET` / `SERVO_AABEN` | `main.py` | 3277 / 6554 (byt dem, hvis låget drejer forkert) |
| `LUK_EFTER_MS` | `main.py` | 5000 ms |
| `SEND_INTERVAL_MS` | `main.py` | 60000 ms (1 minut) |
| `PEER_MAC` | `main.py` | Broadcast – skift til MAC-adressen på ESP32 #1, når den er bygget |
| `ADC_HAELDNING` / `ADC_OFFSET` | `beregninger.py` | 0,001626 / 0,187 |
