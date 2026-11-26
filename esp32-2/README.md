# ESP32 #2 – Emre

EasyBox – låg-enheden. ESP32 #2 styrer låget på køleboksen til insulin. Den gør to ting:

1. Åbner låget med servoen, når IR-strålen foran kassen brydes.
2. Lukker låget igen, når strålen har været hel i 5 sekunder.

Hver gang låget åbner eller lukker, sendes "Låg åbnet" eller "Låg lukket" med MQTT over wifi til lokalserveren. Kan serveren ikke nås, bliver hændelsen ikke sendt, men låget virker stadig.

Batterimålingen er fjernet fra koden, fordi den ikke bruges. Spændingsdeleren på GPIO34 sidder stadig på printet.

## Filer

| Fil | Hvad den gør | Køres på |
|-----|--------------|----------|
| `main.py` | Læser IR-sensoren, styrer servoen og sender låghændelser med MQTT | ESP32 |
| `logik.py` | Lågets logik uden `import machine`: `skal_lukke()` og `låg_besked()` | ESP32 og PC |
| `test_logik.py` | pytest-tests af `logik.py` | PC |
| `selvtest.py` | assert-tests, der køres direkte på ESP32'en | ESP32 |

## Sådan køres koden

**På ESP32 #2 (Thonny):** Gem `main.py` og `logik.py` på MicroPython-enheden.
Lav også `secrets.py` med `WIFI_PASSWORD` og `MQTT_PASSWORD` på enheden. Filen står i `.gitignore`, så den ligger ikke på GitHub.
`main.py` starter automatisk, når ESP32'en tændes.

## Sådan ses assert-testene

Der er fire måder at køre og vise testene på:

**1. VS Code (Testing-panelet)**
1. Klik på kolben (Testing) i venstre side.
2. Klik **Configure Python Tests**, og vælg **pytest** og mappen `esp32-2`.
3. Tryk **Run Tests**. Hver test får et grønt flueben eller et rødt kryds.

**2. pytest i Thonny eller en terminal**
- Thonny: Vælg *Local Python 3* nederst til højre, åbn `test_logik.py`, og tryk F5.
- Terminal: `pip install pytest`, og kør derefter `python -m pytest -v` i mappen `esp32-2`.

Testene bruger `@pytest.mark.parametrize`, så hver værdi vises som sin egen linje, fx `[5000 ms] PASSED`.

**3. Selvtest på ESP32'en**
Vælg ESP32'en (MicroPython) i Thonny, åbn `selvtest.py`, og tryk F5. Den tester den samme logik på ESP32'ens MicroPython og tjekker, at IR-strålen er hel. Fejler et tjek, vises teksten efter kommaet i `assert`, fx `AssertionError: IR-strålen er brudt. Peger sender og modtager på hinanden?`.

**4. GitHub Actions**
Ved hver pull request og hver ændring på `main` kører GitHub selv `flake8` og `pytest` på `esp32-2`. Resultatet ses som et grønt flueben eller et rødt kryds ved committen og i pull requesten. Hele pytest-outputtet ses under fanen **Actions**. Opsætningen ligger i `.github/workflows/esp32-2-tests.yml`.

## Kodestil (flake8)

Koden følger PEP 8 og tjekkes med `flake8`. Den maksimale linjelængde er 99 og er sat i `.flake8` i roden af repoet:

```bash
pip install flake8
flake8 esp32-2
```

I VS Code kan udvidelsen **Flake8** (Microsoft) vise fejlene direkte i koden. Den læser også `.flake8`.

## Pinout

| GPIO | Funktion | Bemærkning |
|------|----------|------------|
| 27 | IR-modtager | `Pin.PULL_UP`. 1 = hel stråle, 0 = brudt |
| 13 | Servomotor | PWM 50 Hz, `duty_u16` |
| 34 | Ikke i brug | Spændingsdeleren til batterimåling sidder på printet |

## Checkliste – hvor ses det i koden?

| Teorielement | Hvor |
|--------------|------|
| Funktionalitet | `main.py`: låget åbner ved brudt stråle, lukker efter 5 s, og låghændelser sendes med MQTT |
| Læsbarhed | Korte funktioner med ét job, danske navne og korte kommentarer |
| Dokumentation | Docstring på hver fil og funktion og denne README |
| Overholdelse af standarder | PEP 8, tjekket med `flake8` (max-line-length 99), også automatisk i GitHub Actions |
| Genanvendelighed | `logik.py` bruger ikke hardware og bruges af både `main.py`, `selvtest.py` og `test_logik.py` |
| Vedligeholdelse | Konstanter (GPIO, servoværdier, tider) står øverst i filerne |
| Robusthed | `try/except` om MQTT-afsendelsen, og forbindelsen oprettes igen, hvis den er tabt. Servoen drejer før afsendelsen, så låget virker uden netværk |
| Testbarhed | Logikken er adskilt fra hardware i `logik.py`, så den kan testes på PC'en |
| Effektivitet | Ingen `time.sleep()` i hovedløkken, kun `time.ticks_ms()` og `ticks_diff()` |
| Skalerbarhed | Nye hændelser sendes med `send(type, tekst)` på et nyt emne under `easybox/hændelse/` |
| Sikkerhed | Passwords ligger i `secrets.py`, som ikke er på GitHub. MQTT-brokeren kræver login |
| pytest / assert | `test_logik.py` (7 tests) og `selvtest.py` på ESP32'en |
| Git / pull requests | Ændringer laves på en branch og merges med en pull request, se nedenfor |
| Kode reviews | Review og godkendelse i hver pull request på GitHub |
| Regex | Serveren tjekker ESP32 #2's beskeder med regex (`server-rpi/opsamler/mqtt_opsamler.py`). `test_logik.py` tjekker, at beskederne passer med serverens regex |

## Git-arbejdsgang

1. Ændringer laves på en branch, fx `esp32-2-oprydning`, ikke direkte på `main`.
2. Ændringen lægges ind med en pull request på GitHub. GitHub Actions kører testene automatisk.
3. Et andet gruppemedlem laver kode-review under **Files changed** og godkender.
4. Pull requesten merges ind i `main`.

## Værdier, der kan justeres

| Konstant | Fil | Værdi |
|----------|-----|-------|
| `SSID` / `BROKER` | `main.py` | `EasyBox-IoT` / `192.168.20.10` (lokalserveren) |
| `SERVO_LUKKET` / `SERVO_ÅBEN` | `main.py` | 3277 / 6554 (byt dem, hvis låget drejer forkert) |
| `LUK_EFTER_MS` | `logik.py` | 5000 ms |
