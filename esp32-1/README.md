# ESP32 #1 (Matt)

EasyBox, den kablede enhed. ESP32 #1 sidder på siden af boksen. Kun temperaturføleren (LMT87) er inde i boksen ved insulinen, på et kabel gennem et hul. ESP32 #1 gør fem ting:

1. Måler temperaturen med LMT87 (kalibreret i vandbad) og sit eget batteri.
2. Modtager batteri og evt. temperatur fra ESP32 #2 over ESP-NOW (fx `BAT:85` eller `BAT:85;TEMP:5.2`). Slået fra lige nu, se "Kendt begrænsning".
3. Viser begge enheders temperatur og batteri samt en status på OLED'en.
4. Tænder motor og buzzer, når en temperatur er uden for 2 til 8 °C (kun når `ALARM_AKTIV = True`).
5. Sender sin temperatur som ét tal pr. linje over USB til serverens `uart_opsamler.py`.

## Filer

| Fil | Hvad den gør | Køres på |
|-----|--------------|----------|
| `beregninger.py` | Rene funktioner uden `import machine`: `temp_fra_mv()`, `bat_procent()`, `vurder()`, `laes_besked()` | ESP32 og PC |
| `main.py` | Læser ADC, modtager ESP-NOW, styrer OLED, motor og buzzer, skriver til USB | ESP32 |
| `ssd1306.py` | Driver til OLED-skærmen | ESP32 |
| `test_beregninger.py` | pytest-tests af `beregninger.py` | PC |

## Sådan køres koden

**På ESP32 #1 (Thonny):** Gem `beregninger.py` og `main.py` på MicroPython-enheden. `ssd1306.py` skal ligge i `/lib` på enheden.
`main.py` starter automatisk, når ESP32'en tændes.

**Tests på PC'en (Thonny):** Vælg *Local Python 3* nederst til højre, åbn `test_beregninger.py` fra PC'en og tryk F5.

**Eller i en terminal** (fra mappen `esp32-1`):

```bash
pip install pytest
```

```bash
python -m pytest -v
```

## Pinout

| GPIO | Funktion | Bemærkning |
|------|----------|------------|
| 34 | LMT87 | ADC1, `ATTN_11DB`, deler 15 kΩ / 100 kΩ |
| 35 | Batterimåling | ADC1, `ATTN_11DB`, deler 2 x 10 kΩ. ADC2 virker ikke, når ESP-NOW er aktiv |
| 25 | Vibrationsmotor | Q1 |
| 26 | Buzzer | Q2, PWM 2 kHz |
| 21 / 22 | OLED SDA / SCL | I2C, SSD1306 128 x 64 |

## Checkliste: hvor ses det i koden?

| Teorielement | Hvor |
|--------------|------|
| Funktionalitet | `main.py`: måler, viser, alarmerer og sender temperaturen til serveren hvert minut |
| Læsbarhed | Korte funktioner med ét job, danske navne, kommentarer ved hver del |
| Dokumentation | Docstring på hver funktion og fil, denne README |
| Overholdelse af standarder | PEP 8 (`snake_case`, `STORE_BOGSTAVER`), max linjelængde 99 |
| Genanvendelighed | `beregninger.py` kan bruges uden hardware, fx på PC'en i testene |
| Vedligeholdelse | Alle konstanter (GPIO, kalibrering, tider) står øverst i filerne |
| Robusthed | Sensorfejl (stik faldet af) giver `None` og "SENSORFEJL" i stedet for en forkert temperatur. `try/except` om afkodning af ESP-NOW-beskeder, procent begrænses til 0 til 100 |
| Testbarhed | Hardware (`main.py`) og beregninger (`beregninger.py`) er adskilt |
| Effektivitet | Med ESP-NOW slået til venter og lytter `esp.recv()` på samme tid. Temperaturen sendes kun hvert minut |
| Skalerbarhed | Beskedformat `NAVN:værdi` kan udvides med `;` (fx `BAT:85;TEMP:5.2;FUGT:40`). Regex-mønsteret `BESKED` skal så udvides med det nye felt |
| Sikkerhed | `laes_besked()` tjekker med regex (et tekstmønster, som beskeden skal passe til), at beskeden fra ESP32 #2 har formen `BAT:85` eller `BAT:85;TEMP:5.2`, og afviser den ellers |
| pytest / assert | `test_beregninger.py` (17 tests) |
| Regex: atoms, sets, klasser | `^`, `$`, `BAT:`, `;TEMP:` (atoms), `\d` (klasse, samme som sættet `[0-9]`) |
| Regex: quantifiers | `+`, `?`, `*` |
| Regex: gruppering | `(\d+)` hentes ud med `group(1)`, og `(;TEMP:...)?` gør temperaturen valgfri |

## Værdier, der kan justeres

| Konstant | Fil | Værdi |
|----------|-----|-------|
| `ESPNOW_AKTIV` | `main.py` | `False` (se "Kendt begrænsning") |
| `ALARM_AKTIV` | `main.py` | `True` (motor og buzzer tænder ved alarm). Sæt til `False` under test, så advarslen kun står på OLED'en |
| `OPDATER_MS` | `main.py` | 2000 ms (måling, OLED og alarm) |
| `SEND_MS` | `main.py` | 60000 ms (1 minut, temperatur til serveren) |
| `ESP2_TIMEOUT_MS` | `main.py` | 1500000 ms (25 minutter uden besked, så vises "ingen data") |
| `KAL_A` / `KAL_B` | `beregninger.py` | 1,133 / -3,23 °C |
| `TEMP_MIN` / `TEMP_MAX` | `beregninger.py` | 2,0 / 8,0 °C |

## Kalibrering af LMT87

Målt i vandbad mod et grilltermometer den 26. november 2026 (4 punkter fra ca. 5 til 22 °C):
`T_rigtig = 1,133 x T_lmt87 - 3,23 °C`, største rest 0,50 °C.

## Kendt begrænsning: ESP-NOW på batteri

ESP-NOW er slået fra i koden lige nu (`ESPNOW_AKTIV = False` i `main.py`). Derfor kører ESP32 #1 stabilt både på USB og på batteri, men den modtager ikke data fra ESP32 #2.

Når ESP-NOW er slået til (`ESPNOW_AKTIV = True`), virker det fint, så længe ESP32 #1 får strøm over USB. Problemet opstår kun på batteri: Her genstarter ESP32'en, hver gang radioen tænder.

- **Målt på batteri, mens ESP-NOW var slået til:** MT3608 (boost-konverteren, der hæver batteriets spænding til 5 V) gav 5,085 V uden ESP32 tilsluttet. Med ESP32 og radio tændt faldt 5V-benet til 3,6 til 3,8 V (samme som batteriet), og ESP32'ens brownout-beskyttelse (genstarter chippen, når spændingen bliver for lav) genstartede chippen. På USB sker det ikke.
- **Strømforbrug (Espressif, ESP32 Series Datasheet):** uden radio bruger ESP32 30 til 68 mA (Table 4-2, Section 4.3.1). Med radio bruger den 95 til 100 mA ved modtagelse og op til 240 mA ved afsendelse (Table 5-4, Section 5.4). Forsyningen bør kunne levere mindst 500 mA (Section 2.5.3 og Table 5-2).
- **Årsag:** Gennemsnittet er ikke problemet. 240 mA ved 5 V svarer til ca. 0,38 A fra batteriet (antaget virkningsgrad 85 %), og det kan MT3608 klare. Problemet er de korte strømspidser, når radioen tænder og sender. MT3608 kan ikke følge med så hurtigt, så 5V-benet falder til batteriets spænding. LDO'en (spændingsregulatoren på ESP32-boardet) skal have ca. 1 V mere ind, end den giver ud, så 3V3-skinnen falder til omkring 2,5 V. Det er tæt på brownout-grænsen, og ESP32'en genstarter.
- **Prøvet uden effekt:** MT3608 hævet til 5,165 V, 5 s pause før radioen tænder, og brownout-genstart slået fra i software.
- **Løsning:** en elektrolytkondensator på 470 µF (16 V) mellem 5V og GND tæt på ESP32, som på ESP32 #2, eller forsyning via USB fra en powerbank. Derefter sættes `ESPNOW_AKTIV = True`.
