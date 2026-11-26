"""
beregninger.py - rene beregninger til EasyBox, ESP32 #1.

Filen bruger ikke "import machine". Derfor kan funktionerne testes med
pytest på PC'en (test_beregninger.py).
"""
import re

# ---------- Konstanter ----------
# LMT87: datablad SNIS170E, ligning 1 (uden andengradsleddet)
LMT_V30 = 2230.8            # mV ved 30 °C
LMT_HAELDNING = 13.582      # mV/°C
DELER_TEMP = (14.89 + 100.0) / 100.0    # (R1 + R2) / R2, målte kΩ
# Kalibrering i vandbad mod grilltermometer 26-11-2026 (4 punkter, største rest 0,50 °C)
KAL_A = 1.133
KAL_B = -3.23               # °C
ADC_MIN_MV = 150            # ADC'en kan ikke måle lavere: sensoren er faldet af

DELER_BAT = 2.0             # 2 x 10 kΩ
VOLT_TOM = 3.0              # 0 %
VOLT_FULD = 4.2             # 100 %

TEMP_MIN = 2.0              # insulin skal holdes mellem 2 og 8 °C
TEMP_MAX = 8.0

# Besked fra ESP32 #2, fx "BAT:85" eller "BAT:85;TEMP:5.2"
# ^ $ = atoms (start og slut), \d = klasse (ciffer), + ? * = quantifiers,
# ( ) = gruppering. MicroPythons re kender ikke {m,n}, så 0-100 tjekkes bagefter.
BESKED = re.compile(r"^BAT:(\d+)(;TEMP:(-?\d+\.?\d*))?$")


def temp_fra_mv(vadc_mv):
    """Returnerer den kalibrerede temperatur i °C, eller None ved sensorfejl."""
    if vadc_mv < ADC_MIN_MV:
        return None
    t_lmt87 = 30 + (LMT_V30 - vadc_mv * DELER_TEMP) / LMT_HAELDNING
    return KAL_A * t_lmt87 + KAL_B


def bat_procent(vadc_mv):
    """Returnerer batteriniveauet i procent (0-100) ud fra spændingen på ADC-benet i mV."""
    andel = (vadc_mv * DELER_BAT / 1000 - VOLT_TOM) / (VOLT_FULD - VOLT_TOM)
    return round(min(max(andel, 0), 1) * 100)


def vurder(temp):
    """Returnerer status til OLED'en: OK, FOR KOLD, FOR VARM eller SENSORFEJL."""
    if temp is None:
        return "SENSORFEJL"
    if temp < TEMP_MIN:
        return "FOR KOLD"
    if temp > TEMP_MAX:
        return "FOR VARM"
    return "OK"


def laes_besked(besked):
    """Returnerer (batteri i %, temperatur eller None) fra ESP32 #2, eller None, hvis ugyldig."""
    match = BESKED.match(besked)
    if match is None or int(match.group(1)) > 100:
        return None
    temp = match.group(3)
    return int(match.group(1)), (None if temp is None else float(temp))
