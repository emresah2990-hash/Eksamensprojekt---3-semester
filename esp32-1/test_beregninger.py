"""
test_beregninger.py - pytest-tests af beregninger.py (ESP32 #1).

Køres på PC'en (ikke på ESP32):
- i Thonny: vælg "Local Python 3", åbn denne fil og tryk F5
- eller i en terminal:  python -m pytest -v
"""
import pytest

from beregninger import bat_procent, laes_besked, temp_fra_mv, vurder


# ---------- temp_fra_mv (værdier fra kalibrering.csv, 26-11-2026) ----------
def test_stuetemperatur():
    """Punkt 5: Vadc 2040,0 mV i vand på 21,80 °C giver ca. 21,34 °C."""
    assert temp_fra_mv(2040.0) == pytest.approx(21.34, abs=0.05)


def test_koldt_vand():
    """Punkt 4: Vadc 2211,1 mV i vand på 5,40 °C giver ca. 4,94 °C."""
    assert temp_fra_mv(2211.1) == pytest.approx(4.94, abs=0.05)


def test_sensor_faldet_af_giver_none():
    """Punkt 3: stikket var faldet af, og ADC'en viste 142 mV."""
    assert temp_fra_mv(142.0) is None


# ---------- bat_procent ----------
def test_fuldt_tomt_og_halvt_batteri():
    assert bat_procent(2100) == 100     # 4,2 V
    assert bat_procent(1500) == 0       # 3,0 V
    assert bat_procent(1800) == 50      # 3,6 V


def test_batteri_begraenses_til_0_og_100():
    assert bat_procent(1000) == 0
    assert bat_procent(2500) == 100


# ---------- vurder ----------
def test_vurder():
    assert vurder(None) == "SENSORFEJL"
    assert vurder(1.9) == "FOR KOLD"
    assert vurder(8.1) == "FOR VARM"
    assert vurder(5.0) == "OK"


def test_graenserne_2_og_8_er_ok():
    assert vurder(2.0) == "OK"
    assert vurder(8.0) == "OK"


# ---------- laes_besked ----------
def test_kun_batteri():
    assert laes_besked("BAT:85") == (85, None)


def test_batteri_og_temperatur():
    assert laes_besked("BAT:85;TEMP:5.2") == (85, 5.2)
    assert laes_besked("BAT:0;TEMP:-1.5") == (0, -1.5)


@pytest.mark.parametrize("besked", ["BAT:101", "BAT:abc", "85", "BAT:", "BAT:85xyz",
                                    "BAT:85;TEMP:", "BAT:-5", "TEMP:5.2"])
def test_ugyldige_beskeder_afvises(besked):
    assert laes_besked(besked) is None


# Kører alle tests, når filen startes direkte (fx med F5 i Thonny)
if __name__ == "__main__":
    pytest.main(["-v", __file__])
