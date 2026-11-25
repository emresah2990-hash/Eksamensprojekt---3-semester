import os
import paho.mqtt.subscribe as subscribe
from dotenv import load_dotenv
from db import gem_hændelse

load_dotenv()


def ved_besked(klient, data, besked):
    hændelsestype = besked.topic.rsplit("/", 1)[-1]
    beskrivelse = besked.payload.decode(errors="ignore")
    gem_hændelse("esp32-2", hændelsestype, beskrivelse)
    print("Hændelse gemt:", hændelsestype, beskrivelse)
    

subscribe.callback(ved_besked, "easybox/hændelse/#", hostname="localhost",
                   auth={"username": "server", "password": os.getenv("MQTT_PASSWORD")})
