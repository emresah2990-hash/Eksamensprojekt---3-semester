import re
import serial
import time
from glob import glob
from db import gem_måling
TEMPERATUR = re.compile(r"[+-]?\d{1,2}\.\d")  # f.eks. 22.6 eller -3.5
# Venter indtil en USB seriel enhed er sat i.

print("Venter på ESP32 i USB")
while not glob("/dev/serial/by-id/*"):
    time.sleep(5)

PORT = glob("/dev/serial/by-id/*")[0]

with serial.Serial(PORT, 115200) as uart:
    for linje in uart:
        tekst = linje.decode(errors="ignore").strip()
        if not TEMPERATUR.fullmatch(tekst):
            print("Ignoreret", tekst)
            continue
        temperatur = float(tekst)
        gem_måling("esp32-1", temperatur)
        print("Måling gemt:", temperatur)
