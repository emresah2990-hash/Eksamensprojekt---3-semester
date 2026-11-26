"""
EasyBox, ESP32 #1 (den kablede enhed).

1. Måler sin temperatur (LMT87, IO34) og sit batteri (IO35).
2. Modtager batteri og evt. temperatur fra ESP32 #2 over ESP-NOW
   (kun når ESPNOW_AKTIV er True, se "Kendt begrænsning" i README.md).
3. Viser begge enheders værdier og den værste status på OLED'en.
4. Tænder motor og buzzer, når en temperatur er uden for 2 til 8 °C
   (kun når ALARM_AKTIV er True, ellers står advarslen kun på OLED'en).
5. Skriver sin temperatur som et tal på én linje over USB. Serverens
   uart_opsamler.py gemmer linjer, der er et tal, og ignorerer resten.

Beregningerne ligger i beregninger.py, så de kan testes med pytest på PC'en.
"""
import time

import espnow
import network
from machine import ADC, I2C, PWM, Pin
from ssd1306 import SSD1306_I2C

from beregninger import bat_procent, laes_besked, temp_fra_mv, vurder

# ---------- Konstanter ----------
TEMP_PIN = 34       # LMT87 via 15 kΩ / 100 kΩ deler (ADC1)
BAT_PIN = 35        # batteri via 2 x 10 kΩ deler (ADC1, ADC2 virker ikke med ESP-NOW)
MOTOR_PIN = 25      # Q1, vibrationsmotor
BUZZER_PIN = 26     # Q2, buzzer
SDA_PIN = 21        # OLED, I2C
SCL_PIN = 22

ALARM_AKTIV = True          # False: advarslen står kun på OLED'en (bruges under test)
ESPNOW_AKTIV = False        # False: radioen får MT3608 til at dykke på batteri (brownout)
ANTAL = 32                  # ADC-målinger pr. gennemsnit
OPDATER_MS = 2000           # måling, OLED og alarm hvert 2. sekund
SEND_MS = 60000             # temperaturen sendes til serveren hvert minut
ESP2_TIMEOUT_MS = 1500000   # 2,5 x ESP32 #2's sendeinterval (10 min), så vises "ingen data"

# ---------- Hardware ----------
temp_adc = ADC(Pin(TEMP_PIN))
bat_adc = ADC(Pin(BAT_PIN))
for adc in (temp_adc, bat_adc):
    adc.atten(ADC.ATTN_11DB)        # måleområde op til ca. 3,3 V
motor = Pin(MOTOR_PIN, Pin.OUT, value=0)
buzzer = PWM(Pin(BUZZER_PIN), freq=2000)
buzzer.duty_u16(0)
oled = SSD1306_I2C(128, 64, I2C(0, sda=Pin(SDA_PIN), scl=Pin(SCL_PIN)))

esp = None
if ESPNOW_AKTIV:
    network.WLAN(network.STA_IF).active(True)   # ESP-NOW kræver, at radioen er tændt
    esp = espnow.ESPNow()
    esp.active(True)


# ---------- Funktioner ----------
def mv(adc):
    """Returnerer gennemsnittet af ANTAL målinger i mV (dæmper støj)."""
    return sum(adc.read_uv() for _ in range(ANTAL)) / ANTAL / 1000


def linje(navn, temp, bat):
    """Laver én linje til OLED'en, fx "#1   5.2C  85%"."""
    t = " --- " if temp is None else "%5.1fC" % temp
    return "%s %s %3d%%" % (navn, t, bat)


def vis(temp1, bat1, esp2, status):
    """Skriver begge enheders værdier og status på OLED'en."""
    oled.fill(0)
    oled.text("EasyBox", 0, 0)
    oled.text(linje("#1", temp1, bat1), 0, 16)
    if esp2:
        oled.text(linje("#2", esp2[1], esp2[0]), 0, 28)
    else:
        oled.text("#2 ingen data" if esp else "#2 ESP-NOW fra", 0, 28)
    oled.text(status, 0, 48)
    oled.show()


# ---------- Hovedløkke ----------
# Med ESP-NOW venter esp.recv() højst OPDATER_MS på en besked fra ESP32 #2,
# så løkken både sover og lytter på samme tid. Uden ESP-NOW sover den bare.
esp2 = None
esp2_tid = sidst_vist = time.ticks_ms()
sidst_sendt = time.ticks_add(sidst_vist, -SEND_MS)    # send første måling med det samme

while True:
    if esp:
        _, besked = esp.recv(OPDATER_MS)
    else:
        time.sleep_ms(OPDATER_MS)
        besked = None
    nu = time.ticks_ms()

    if besked:
        try:
            data = laes_besked(besked.decode())
        except UnicodeError:
            data = None
        if data:
            esp2, esp2_tid = data, nu
    if esp2 and time.ticks_diff(nu, esp2_tid) > ESP2_TIMEOUT_MS:
        esp2 = None

    if time.ticks_diff(nu, sidst_vist) < OPDATER_MS:
        continue
    sidst_vist = nu

    temp1 = temp_fra_mv(mv(temp_adc))
    statusser = [vurder(temp1)]
    if esp2 and esp2[1] is not None:
        statusser.append(vurder(esp2[1]))
    status = next((s for s in statusser if s != "OK"), "OK")

    alarm = ALARM_AKTIV and status in ("FOR KOLD", "FOR VARM")
    motor.value(alarm)
    buzzer.duty_u16(32768 if alarm else 0)
    vis(temp1, bat_procent(mv(bat_adc)), esp2, status)

    if temp1 is not None and time.ticks_diff(nu, sidst_sendt) >= SEND_MS:
        print("%.2f" % temp1)       # én linje med et tal til uart_opsamler.py
        sidst_sendt = nu
