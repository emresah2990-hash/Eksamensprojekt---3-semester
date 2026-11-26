"""
EasyBox, ESP32 #2 (låg-enheden).

1. Åbner låget med servoen, når IR-strålen foran kassen brydes.
2. Lukker låget igen, når strålen har været hel i 5 sekunder.

Hændelserne sendes med MQTT over wifi til lokalserveren, som gemmer dem i databasen.
"""
import time

import network
from machine import PWM, Pin
from umqtt.simple import MQTTClient

from logik import låg_besked, skal_lukke
from secrets import WIFI_PASSWORD, MQTT_PASSWORD    # ligger kun på ESP32'en, ikke på GitHub

# ---------- Konstanter ----------
SSID = "EasyBox-IoT"
BROKER = "192.168.20.10"            # lokalserveren
EMNE = "easybox/hændelse/"          # + type, f.eks. easybox/hændelse/låg

IR_PIN = 27         # 1 = stråle hel, 0 = stråle brudt
SERVO_PIN = 13      # MG90S servomotor

SERVO_LUKKET = 3277     # duty_u16 værdier, testet på kredsløbet
SERVO_ÅBEN = 6554       # byt de to værdier, hvis låget drejer den forkerte vej

# ---------- Hardware og netværk ----------
ir_sensor = Pin(IR_PIN, Pin.IN, Pin.PULL_UP)   # PULL_UP: pinnen står på 1, når strålen er hel
servo = PWM(Pin(SERVO_PIN), freq=50)           # servoer styres med 50 Hz PWM
servo.duty_u16(SERVO_LUKKET)        # låget starter lukket

wlan = network.WLAN(network.STA_IF)
mqtt = MQTTClient("esp32-2", BROKER, user="esp32", password=MQTT_PASSWORD)


# ---------- Funktioner ----------
def forbind():
    """Forbinder til wifi og serveren. Lykkes det ikke, prøver send() igen senere."""
    wlan.active(True)
    if not wlan.isconnected():
        wlan.disconnect()           # stop et gammelt forsøg efter en soft reboot
        wlan.connect(SSID, WIFI_PASSWORD)
        for _ in range(10):         # vent op til 10 sekunder på wifi
            if wlan.isconnected():
                break
            time.sleep(1)
    try:
        mqtt.connect()
        print("Forbundet til", BROKER)
    except OSError:
        print("Kan ikke nå serveren endnu")


def send(hændelsestype, tekst):
    """Sender en hændelse. Er forbindelsen tabt, forbinder den igen og prøver én gang til."""
    emne = (EMNE + hændelsestype).encode()   # bytes, så æøå i emnet får den rigtige længde
    try:
        mqtt.publish(emne, tekst.encode())
    except OSError:
        try:
            mqtt.connect()
            mqtt.publish(emne, tekst.encode())
        except OSError:
            print("Ingen forbindelse, ikke sendt:", tekst)
            return
    print("Sendt:", hændelsestype, tekst)


def sæt_låg(åben):
    """Drejer servoen først og melder det bagefter, så låget aldrig venter på netværket."""
    servo.duty_u16(SERVO_ÅBEN if åben else SERVO_LUKKET)
    send("låg", låg_besked(åben))


# ---------- Hovedløkke ----------
# Ingen time.sleep(): løkken tjekker IR-sensoren hele tiden og bruger
# time.ticks_ms() til at se, om låget skal lukkes.
forbind()
låg_åben = False
sidst_brudt = time.ticks_ms()

while True:
    nu = time.ticks_ms()

    if ir_sensor.value() == 0:          # strålen er brudt: åbn låget
        sidst_brudt = nu                # tiden starter forfra, så længe strålen er brudt
        if not låg_åben:
            sæt_låg(True)
            låg_åben = True

    # ticks_diff() regner rigtigt, selv når ticks_ms() løber rundt og starter forfra
    if skal_lukke(låg_åben, time.ticks_diff(nu, sidst_brudt)):
        sæt_låg(False)                  # strålen har været hel i 5 s: luk låget
        låg_åben = False
