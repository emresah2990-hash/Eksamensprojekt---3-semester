# Lokal server (Raspberry Pi 4) – Lukas

Lokalserveren modtager data fra begge ESP32'er, gemmer dem i PostgreSQL og viser dem på hjemmesiden.

## Filer

| Fil | Hvad den gør |
|-----|--------------|
| `opsamler/uart_opsamler.py` | Læser temperaturer fra ESP32 #1 over USB og gemmer dem, hvis de passer med regex |
| `opsamler/mqtt_opsamler.py` | Modtager låghændelser fra ESP32 #2 over MQTT og gemmer dem, hvis de passer med regex |
| `opsamler/db.py` | Gemmer målinger og hændelser i databasen `easybox` |
| `web/app.py` | Flask-hjemmeside med login, graf og API (`/api/maalinger` med bearer token) |
| `web/templates/` | Jinja-skabeloner til forsiden og loginsiden |
| `web/static/style.css` | Hjemmesidens udseende |
| `bash script til Zero2W` | Kopi af backup-scriptet, der kører på Raspberry Pi Zero 2 W (se `backup-rpi-mini`) |

## Database

Tabellerne `målinger` (enhed, temperatur, tidspunkt) og `hændelser` (enhed, type, beskrivelse, tidspunkt).
Opsamlerne bruger databasebrugeren `easybox_app` og hjemmesiden `easybox_web`.

## Hemmeligheder

Passwords og token ligger i `.env` på serveren og er ikke på GitHub:
`DB_PASSWORD`, `MQTT_PASSWORD`, `API_TOKEN`, `WEB_USER` og `WEB_PASSWORD_HASH`.
