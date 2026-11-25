#Scriptet er meget simpelt, det gemmer målinger og hændelser med easybox_app, som kun må læse og indsætte.
import os

import psycopg
from dotenv import load_dotenv

load_dotenv()

FORBINDELSE = {"host": "localhost", "dbname": "easybox",
               "user": "easybox_app", "password": os.getenv("DB_PASSWORD")}

def gem_måling(enhed, temperatur):
    with psycopg.connect(**FORBINDELSE) as conn:
        conn.execute("INSERT INTO målinger (enhed, temperatur) VALUES (%s, %s)",
                     (enhed, temperatur))
    
def gem_hændelse(enhed, hændelsestype, beskrivelse):
    with psycopg.connect(**FORBINDELSE) as conn:
        conn.execute("INSERT INTO hændelser (enhed, type, beskrivelse) VALUES (%s, %s, %s)",
                     (enhed, hændelsestype, beskrivelse))
        