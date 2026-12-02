# Lokal server (Raspberry Pi 4) – Lukas

Lokalserveren modtager data fra begge ESP32'er, gemmer dem i PostgreSQL og viser dem på hjemmesiden.

## Filer

| Fil | Hvad den gør |
|-----|--------------|
| `opsamler/samlet_opsamler.py` | Starter begge opsamlere samtidig, MQTT i en tråd og UART i hovedtråden |
| `opsamler/uart_opsamler.py` | Læser temperaturer fra ESP32 #1 over USB og gemmer dem, hvis de passer med regex |
| `opsamler/mqtt_opsamler.py` | Modtager låghændelser fra ESP32 #2 over MQTT og gemmer dem, hvis de passer med regex |
| `opsamler/db.py` | Gemmer målinger og hændelser i databasen `easybox` |
| `web/app.py` | Flask-hjemmeside med login, graf og API (`/api/maalinger` og `/api/alarmdage`, med login eller bearer token) |
| `web/templates/` | Jinja-skabeloner til forsiden og loginsiden |
| `web/static/style.css` | Hjemmesidens udseende |
| `database/brugere.sql` | Opretter databasebrugerne |
| `database/schema.sql` | Opretter tabellerne, `slet_gamle_data` og rettighederne |
| `database/alarmdage.sql` | GROUP BY og HAVING: dage med temperatur uden for 2 til 8 °C |

## Database

Tabellerne er `målinger` (tidspunkt, enhed, temperatur, uden_for_område) og `hændelser` (tidspunkt, enhed, type, beskrivelse).

Opsamlerne bruger brugeren `easybox_app` (læse og gemme), hjemmesiden `easybox_web` (kun læse) og backupserveren `easyboxbackup` (kun læse).

`slet_gamle_data(dage)` sletter målinger og hændelser, der er ældre end det angivne antal dage.

## Sådan køres koden

```bash
python3 opsamler/samlet_opsamler.py
python3 web/app.py
```

Hjemmesiden kører med HTTPS på port 443 og kræver `cert.pem` og `key.pem` i mappen `web`.

## Hemmeligheder

Passwords og token ligger i `.env` på serveren og er ikke på GitHub:
`DB_PASSWORD`, `MQTT_PASSWORD`, `API_TOKEN`, `WEB_USER` og `WEB_PASSWORD_HASH`.
