import os
import re
import paho.mqtt.subscribe as subscribe
from dotenv import load_dotenv
from db import gem_hændelse

load_dotenv()
# Gruppen fanger typen fra emnet, f.eks. låg
EMNE = re.compile(r"easybox/hændelse/([a-zæøå]+)")
# De eneste beskeder, serveren godtager
BESKED = re.compile(r"Låg (åbnet|lukket)")


def ved_besked(klient, data, besked):
    """Gemmer kun beskeder i det aftalte format."""
    emne = EMNE.fullmatch(besked.topic)
    beskrivelse = besked.payload.decode(errors="ignore")
    if not emne or not BESKED.fullmatch(beskrivelse):
        print("Ignoreret:", besked.topic, beskrivelse)
        return
    gem_hændelse("esp32-2", emne.group(1), beskrivelse)
    print("Hændelse gemt:", emne.group(1), beskrivelse)


subscribe.callback(ved_besked, "easybox/hændelse/#", hostname="localhost",
                   auth={"username": "server", "password": os.getenv("MQTT_PASSWORD")})
