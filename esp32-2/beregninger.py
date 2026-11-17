"""
beregninger.py - rene beregninger til EasyBox, ESP32 #2.

Filen bruger ikke "import machine". Derfor kan funktionerne testes med
pytest på PC'en og genbruges på ESP32 #1, når den skal læse beskeden.
"""
import re

# ---------- Konstanter ----------
# Kalibrering, målt på kredsløbet: U_bat = ADC_HAELDNING * ADC + ADC_OFFSET
ADC_HAELDNING = 0.001626    # volt pr. ADC-trin
ADC_OFFSET = 0.187          # volt

# Batteriets spændingsområde
VOLT_TOM = 3.0              # 0 %   (svarer til ADC 1730)
VOLT_FULD = 4.2             # 100 % (svarer til ADC 2468)


def adc_til_volt(adc_vaerdi):
    """Omregner en ADC-værdi til batteriets spænding i volt."""
    return ADC_HAELDNING * adc_vaerdi + ADC_OFFSET


def volt_til_procent(volt):
    """Omregner batteriets spænding til procent (begrænset til 0-100)."""
    procent = (volt - VOLT_TOM) / (VOLT_FULD - VOLT_TOM) * 100
    if procent < 0:
        procent = 0
    if procent > 100:
        procent = 100
    return round(procent)


def lav_besked(procent):
    """Laver beskeden til ESP32 #1, fx "BAT:85".

    Flere værdier kan tilføjes senere med ";" imellem, fx "BAT:85;IR:1".
    """
    return "BAT:" + str(procent)


def tjek_besked(besked):
    """Returnerer True, hvis beskeden er "BAT:<tal>" og tallet er 0-100.

    På ESP32 #1 kommer beskeden som bytes og skal først have .decode().
    """
    # ^ og $   = atoms: starten og slutningen af teksten
    # B, A, T  = atoms: præcis de bogstaver
    # \d       = klasse: et ciffer (samme som sættet [0-9])
    # +        = quantifier: et eller flere
    # ( )      = gruppering: tallet kan hentes ud med group(1)
    match = re.match(r"^BAT:(\d+)$", besked)
    if match is None:
        return False

    # MicroPythons re kender ikke {m,n}, så 0-100 tjekkes med en almindelig if
    procent = int(match.group(1))
    if procent > 100:
        return False
    return True
