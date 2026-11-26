"""
test_logik.py - pytest-tests af logik.py. Køres på PC'en, ikke på ESP32'en.

Tjekker, at låget lukker efter 5 s, og at beskederne har den tekst, serveren godtager.

Testene kan køres på flere måder:
- VS Code: klik på kolben (Testing) i venstre side og tryk "Run Tests"
- Thonny: vælg "Local Python 3" nederst til højre og tryk F5
- terminal: python -m pytest -v
"""
import re

import pytest

from logik import LUK_EFTER_MS, låg_besked, skal_lukke

# Samme regex som serveren bruger i server-rpi/opsamler/mqtt_opsamler.py
SERVER_BESKED = re.compile(r"Låg (åbnet|lukket)")


# ---------- skal_lukke ----------
# parametrize kører den samme test med flere værdier.
# Med "pytest -v" vises hver værdi som sin egen linje med PASSED eller FAILED.
@pytest.mark.parametrize(
    "ms_siden_brudt, forventet",
    [
        (0, False),                     # strålen er lige blevet brudt
        (LUK_EFTER_MS, False),          # præcis 5 s: ikke endnu
        (LUK_EFTER_MS + 1, True),       # over 5 s: luk låget
    ],
    ids=["0 ms", "5000 ms", "5001 ms"],
)
def test_aabent_laag_lukker_efter_5_sekunder(ms_siden_brudt, forventet):
    assert skal_lukke(True, ms_siden_brudt) == forventet


def test_lukket_laag_lukkes_ikke_igen():
    """Servoen skal ikke køre igen, når låget allerede er lukket."""
    assert not skal_lukke(False, 60000)


# ---------- låg_besked ----------
def test_laag_besked():
    assert låg_besked(True) == "Låg åbnet"
    assert låg_besked(False) == "Låg lukket"


@pytest.mark.parametrize("åben", [True, False], ids=["aabnet", "lukket"])
def test_serveren_godtager_beskeden(åben):
    """Beskeden skal passe med serverens regex, ellers bliver den ikke gemt."""
    besked = låg_besked(åben)
    # Teksten efter kommaet vises kun, hvis testen fejler
    assert SERVER_BESKED.fullmatch(besked), "Serveren ville afvise: " + besked


# Kører alle tests, når filen startes direkte (fx med F5 i Thonny)
if __name__ == "__main__":
    pytest.main(["-v", __file__])
