"""
selvtest.py - assert-tests, der køres direkte på ESP32 #2.

MicroPython har ikke pytest, så her bruges almindelige assert-sætninger.
Sådan: vælg ESP32'en (MicroPython) nederst til højre i Thonny, åbn filen og tryk F5.
Fejler en test, stopper den med AssertionError og teksten efter kommaet.
"""
from machine import Pin

from logik import LUK_EFTER_MS, låg_besked, skal_lukke

IR_PIN = 27     # samme pin som i main.py

# ---------- Logik (de samme tjek som i pytest, men på ESP32'ens MicroPython) ----------
assert skal_lukke(True, LUK_EFTER_MS + 1), "Låget lukker ikke efter 5 s"
assert not skal_lukke(True, LUK_EFTER_MS), "Låget lukker for tidligt"
assert not skal_lukke(False, 60000), "Et lukket låg bliver lukket igen"
print("OK: skal_lukke")

assert låg_besked(True) == "Låg åbnet", "Forkert tekst, når låget åbner"
assert låg_besked(False) == "Låg lukket", "Forkert tekst, når låget lukker"
print("OK: låg_besked")

# ---------- Hardware ----------
# Kør testen, mens der ikke er noget mellem sender og modtager
ir_sensor = Pin(IR_PIN, Pin.IN, Pin.PULL_UP)
assert ir_sensor.value() == 1, "IR-strålen er brudt. Peger sender og modtager på hinanden?"
print("OK: IR-strålen er hel")

print("Alle selvtests er bestået")
