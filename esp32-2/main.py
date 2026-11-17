"""
main.py - EasyBox, ESP32 #2 (låg-enheden).

Programmet gør tre ting:
1. Åbner låget med servoen, når IR-strålen foran kassen brydes.
2. Lukker låget igen, når strålen har været hel i 5 sekunder.
3. Måler batteriet og sender niveauet i procent til ESP32 #1 med ESP-NOW.

Beregningerne ligger i beregninger.py, så de kan testes med pytest på PC'en.
"""
import time

import espnow
import network
from machine import ADC, PWM, Pin

from beregninger import adc_til_volt, volt_til_procent, lav_besked, tjek_besked

# ---------- Konstanter ----------
# GPIO-numre
BATTERI_PIN = 34    # ADC1 - ADC2 virker ikke, når ESP-NOW er aktiv
IR_PIN = 27         # IR-modtager: 1 = stråle hel, 0 = stråle brudt
SERVO_PIN = 13      # MG90S servomotor

# Servo (duty_u16-værdierne er testet på kredsløbet)
SERVO_FREKVENS = 50     # Hz - standard for servomotorer
SERVO_LUKKET = 3277
SERVO_AABEN = 6554

# Målinger og tider
ANTAL_MAALINGER = 20        # ADC-værdier pr. batterimåling
SEND_INTERVAL_MS = 60000    # batteriniveauet sendes hvert minut
LUK_EFTER_MS = 5000         # låget lukker 5 s efter strålen sidst var brudt

# ESP-NOW
WIFI_KANAL = 1                          # samme kanal som ESP32 #1
PEER_MAC = b"\xff\xff\xff\xff\xff\xff"  # broadcast, indtil ESP32 #1 er bygget

# ---------- Opsætning af hardware ----------
batteri_adc = ADC(Pin(BATTERI_PIN))
batteri_adc.atten(ADC.ATTN_11DB)    # måleområde op til ca. 3,3 V

ir_sensor = Pin(IR_PIN, Pin.IN, Pin.PULL_UP)

servo = PWM(Pin(SERVO_PIN), freq=SERVO_FREKVENS)
servo.duty_u16(SERVO_LUKKET)        # låget starter lukket

# ---------- Opsætning af ESP-NOW ----------
wlan = network.WLAN(network.STA_IF)
wlan.active(True)                   # Wi-Fi skal være tændt for ESP-NOW
wlan.config(channel=WIFI_KANAL)

esp_now = espnow.ESPNow()
esp_now.active(True)
esp_now.add_peer(PEER_MAC)


# ---------- Funktioner ----------
def laes_adc():
    """Læser ADC'en 20 gange og returnerer gennemsnittet (dæmper støj)."""
    total = 0
    for _ in range(ANTAL_MAALINGER):
        total = total + batteri_adc.read()
    return total / ANTAL_MAALINGER


def send_besked(besked):
    """Sender beskeden med ESP-NOW. Programmet kører videre ved fejl."""
    try:
        if esp_now.send(PEER_MAC, besked):
            print("Sendt:", besked)
        else:
            print("ESP32 #1 svarede ikke:", besked)
    except OSError as fejl:
        print("Fejl ved afsendelse:", fejl)


def send_batteri():
    """Måler batteriet og sender niveauet i procent til ESP32 #1."""
    volt = adc_til_volt(laes_adc())
    procent = volt_til_procent(volt)
    besked = lav_besked(procent)
    if tjek_besked(besked):
        send_besked(besked)
    else:
        print("Ugyldig besked, sendes ikke:", besked)


def aabn_laag():
    """Drejer servoen, så låget åbner."""
    servo.duty_u16(SERVO_AABEN)
    print("Låget åbner")


def luk_laag():
    """Drejer servoen, så låget lukker."""
    servo.duty_u16(SERVO_LUKKET)
    print("Låget lukker")


# ---------- Hovedløkke ----------
# Ingen time.sleep(): løkken tjekker IR-sensoren hele tiden og bruger
# time.ticks_ms() til at se, om det er tid til at måle batteriet.
laag_aaben = False
sidst_brudt = time.ticks_ms()
sidst_sendt = time.ticks_ms()

send_batteri()      # send én gang med det samme ved opstart

while True:
    nu = time.ticks_ms()

    # Strålen er brudt (0): åbn låget og husk tidspunktet
    if ir_sensor.value() == 0:
        sidst_brudt = nu
        if not laag_aaben:
            aabn_laag()
            laag_aaben = True

    # Strålen har været hel længe nok: luk låget
    if laag_aaben and time.ticks_diff(nu, sidst_brudt) > LUK_EFTER_MS:
        luk_laag()
        laag_aaben = False

    # Det er tid til en ny batterimåling
    if time.ticks_diff(nu, sidst_sendt) >= SEND_INTERVAL_MS:
        send_batteri()
        sidst_sendt = nu
