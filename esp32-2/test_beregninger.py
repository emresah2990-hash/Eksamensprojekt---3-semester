"""
test_beregninger.py - pytest-tests af beregninger.py.

Køres på PC'en (ikke på ESP32):
- i Thonny: vælg "Local Python 3", åbn denne fil og tryk F5
- eller i en terminal:  python -m pytest -v
"""
import pytest

from beregninger import adc_til_volt, volt_til_procent, lav_besked, tjek_besked


# ---------- adc_til_volt ----------
def test_adc_1730_giver_3_volt():
    """ADC 1730 svarer til et tomt batteri (3,0 V)."""
    assert round(adc_til_volt(1730), 2) == 3.0


def test_adc_2468_giver_4_2_volt():
    """ADC 2468 svarer til et fuldt batteri (4,2 V)."""
    assert round(adc_til_volt(2468), 2) == 4.2


# ---------- volt_til_procent ----------
def test_adc_1730_giver_0_procent():
    volt = adc_til_volt(1730)
    assert volt_til_procent(volt) == 0


def test_adc_2468_giver_100_procent():
    volt = adc_til_volt(2468)
    assert volt_til_procent(volt) == 100


def test_midt_i_omraadet_giver_50_procent():
    assert volt_til_procent(3.6) == 50


def test_for_lav_spaending_begraenses_til_0():
    assert volt_til_procent(2.5) == 0


def test_for_hoej_spaending_begraenses_til_100():
    assert volt_til_procent(5.0) == 100


# ---------- lav_besked ----------
def test_lav_besked():
    assert lav_besked(85) == "BAT:85"


# ---------- tjek_besked ----------
def test_gyldige_beskeder_godkendes():
    assert tjek_besked("BAT:85")
    assert tjek_besked("BAT:0")
    assert tjek_besked("BAT:100")


def test_bogstaver_i_stedet_for_tal_afvises():
    assert not tjek_besked("BAT:abc")


def test_tal_uden_bat_afvises():
    assert not tjek_besked("85")


def test_tal_over_100_afvises():
    assert not tjek_besked("BAT:101")


def test_negativt_tal_afvises():
    assert not tjek_besked("BAT:-5")


def test_tom_vaerdi_afvises():
    assert not tjek_besked("BAT:")


def test_ekstra_tekst_afvises():
    assert not tjek_besked("BAT:85xyz")


def test_lav_besked_giver_gyldig_besked():
    """Det, som ESP32 #2 sender, skal kunne godkendes af ESP32 #1."""
    besked = lav_besked(42)
    assert tjek_besked(besked)


# Kører alle tests, når filen startes direkte (fx med F5 i Thonny)
if __name__ == "__main__":
    pytest.main(["-v", __file__])
