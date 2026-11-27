"""
EasyBox, ESP32 #1 (den kablede enhed).

1. Måler sin temperatur (LMT87, IO34) og sit batteri (IO35).
2. Viser temperatur, batteri og status på OLED'en.
3. Tænder motor og buzzer, når temperaturen er uden for 2 til 8 °C
   (kun når ALARM_AKTIV er True, ellers står advarslen kun på OLED'en).
4. Skriver sin temperatur som et tal med én decimal på én linje over USB.
   Serverens uart_opsamler.py gemmer linjer, der er et tal, og ignorerer resten.

Beregningerne ligger i beregninger.py, så de kan testes med pytest på PC'en.
"""
import time

from machine import ADC, I2C, PWM, Pin
from ssd1306 import SSD1306_I2C

from beregninger import bat_procent, temp_fra_mv, vurder

# ---------- Konstanter ----------
TEMP_PIN = 34       # LMT87 via 15 kΩ / 100 kΩ deler (ADC1)
BAT_PIN = 35        # batteri via 2 x 10 kΩ deler (ADC1)
MOTOR_PIN = 25      # Q1, vibrationsmotor
BUZZER_PIN = 26     # Q2, buzzer
SDA_PIN = 21        # OLED, I2C
SCL_PIN = 22

ALARM_AKTIV = True      # False: advarslen står kun på OLED'en (bruges under test)
ANTAL = 32              # ADC-målinger pr. gennemsnit
OPDATER_MS = 2000       # måling, OLED og alarm hvert 2. sekund
SEND_MS = 60000         # temperaturen sendes til serveren hvert minut

# ---------- Hardware ----------
temp_adc = ADC(Pin(TEMP_PIN))
bat_adc = ADC(Pin(BAT_PIN))
for adc in (temp_adc, bat_adc):
    adc.atten(ADC.ATTN_11DB)        # måleområde op til ca. 3,3 V
motor = Pin(MOTOR_PIN, Pin.OUT, value=0)
buzzer = PWM(Pin(BUZZER_PIN), freq=2000)
buzzer.duty_u16(0)
oled = SSD1306_I2C(128, 64, I2C(0, sda=Pin(SDA_PIN), scl=Pin(SCL_PIN)))


# ---------- Funktioner ----------
def mv(adc):
    """Returnerer gennemsnittet af ANTAL målinger i mV (dæmper støj)."""
    return sum(adc.read_uv() for _ in range(ANTAL)) / ANTAL / 1000


def vis(temp, bat, status):
    """Skriver temperatur, batteri og status på OLED'en."""
    oled.fill(0)
    oled.text("EasyBox", 0, 0)
    oled.text("Temp:  " + (" ---" if temp is None else "%5.1fC" % temp), 0, 16)
    oled.text("Batteri: %3d%%" % bat, 0, 28)
    oled.text(status, 0, 48)
    oled.show()


# ---------- Hovedløkke ----------
sidst_sendt = time.ticks_add(time.ticks_ms(), -SEND_MS)    # send første måling med det samme

while True:
    temp = temp_fra_mv(mv(temp_adc))
    status = vurder(temp)

    alarm = ALARM_AKTIV and status in ("FOR KOLD", "FOR VARM")
    motor.value(alarm)
    buzzer.duty_u16(32768 if alarm else 0)
    vis(temp, bat_procent(mv(bat_adc)), status)

    nu = time.ticks_ms()
    if temp is not None and time.ticks_diff(nu, sidst_sendt) >= SEND_MS:
        print("%.1f" % temp)        # fx 5.2, samme format som uart_opsamler.py tjekker
        sidst_sendt = nu

    time.sleep_ms(OPDATER_MS)
