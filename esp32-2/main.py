"""
EasyBox, ESP32 #2 (låg enheden).

1. Åbner låget med servoen, når IR strålen foran kassen brydes.
2. Lukker låget igen, når strålen har været hel i 5 sekunder.
3. Måler batteriet og sender niveauet i procent.

Alt sendes med MQTT over wifi til lokalserveren og gemmes som hændelser.
Beregningerne ligger i beregninger.py, så de kan testes med pytest på PC'en.
"""
import time

import network
from machine import ADC, PWM, Pin
from umqtt.simple import MQTTClient

from beregninger import adc_til_volt, volt_til_procent, lav_besked, tjek_besked
from secrets import WIFI_PASSWORD, MQTT_PASSWORD

# ---------- Konstanter ----------
SSID = "EasyBox-IoT"
BROKER = "192.168.20.10"            # lokalserveren
EMNE = "easybox/hændelse/"          # + type, f.eks. easybox/hændelse/låg

BATTERI_PIN = 34    # ADC1, da ADC2 ikke virker, når wifi er tændt
IR_PIN = 27         # 1 = stråle hel, 0 = stråle brudt
SERVO_PIN = 13      # MG90S servomotor

SERVO_LUKKET = 3277     # duty_u16 værdier, testet på kredsløbet
SERVO_ÅBEN = 6554

ANTAL_MÅLINGER = 20         # ADC målinger pr. batterimåling
SEND_INTERVAL_MS = 600000   # batteriet sendes hvert 10. minut
LUK_EFTER_MS = 5000         # låget lukker 5 s efter strålen sidst var brudt

# ---------- Hardware og netværk ----------
batteri_adc = ADC(Pin(BATTERI_PIN))
batteri_adc.atten(ADC.ATTN_11DB)    # måleområde op til ca. 3,3 V
ir_sensor = Pin(IR_PIN, Pin.IN, Pin.PULL_UP)
servo = PWM(Pin(SERVO_PIN), freq=50)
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


def send_batteri():
    """Måler batteriet 20 gange, tager gennemsnittet og sender det i procent."""
    adc = sum(batteri_adc.read() for _ in range(ANTAL_MÅLINGER)) / ANTAL_MÅLINGER
    besked = lav_besked(volt_til_procent(adc_til_volt(adc)))
    if tjek_besked(besked):
        send("batteri", besked)
    else:
        print("Ugyldig besked, sendes ikke:", besked)


def sæt_låg(åben):
    """Drejer servoen først og melder det bagefter, så låget aldrig venter på netværket."""
    servo.duty_u16(SERVO_ÅBEN if åben else SERVO_LUKKET)
    send("låg", "Låg åbnet" if åben else "Låg lukket")


# ---------- Hovedløkke ----------
# Ingen time.sleep(): løkken tjekker IR sensoren hele tiden og bruger
# time.ticks_ms() til at se, om låget skal lukkes, eller batteriet skal måles.
forbind()
send_batteri()      # send én gang med det samme ved opstart
låg_åben = False
sidst_brudt = sidst_sendt = time.ticks_ms()

while True:
    nu = time.ticks_ms()

    if ir_sensor.value() == 0:          # strålen er brudt: åbn låget
        sidst_brudt = nu
        if not låg_åben:
            sæt_låg(True)
            låg_åben = True

    if låg_åben and time.ticks_diff(nu, sidst_brudt) > LUK_EFTER_MS:
        sæt_låg(False)                  # strålen har været hel i 5 s: luk låget
        låg_åben = False

    if time.ticks_diff(nu, sidst_sendt) >= SEND_INTERVAL_MS:
        send_batteri()
        sidst_sendt = nu