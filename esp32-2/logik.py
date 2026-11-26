"""
logik.py - lågets logik til EasyBox, ESP32 #2.

Filen bruger ikke "import machine". Derfor kan den køre både på ESP32'en
og på PC'en, hvor funktionerne testes med pytest (test_logik.py).
"""

LUK_EFTER_MS = 5000     # låget lukker, når strålen har været hel i 5 s


def skal_lukke(låg_åben, ms_siden_brudt):
    """Returnerer True, når låget er åbent, og strålen har været hel i over 5 s."""
    return låg_åben and ms_siden_brudt > LUK_EFTER_MS


def låg_besked(åben):
    """Laver teksten til serveren. Serveren gemmer kun "Låg åbnet" og "Låg lukket"."""
    if åben:
        return "Låg åbnet"
    return "Låg lukket"
