# Backup (Raspberry Pi Zero 2 W)

Backupserveren står i VLAN 100 (192.168.100.10) og henter selv en kopi af databasen fra lokalserveren (pull). På den måde har lokalserveren ikke adgang til backuppen.

## Filer

| Fil | Hvad den gør |
|-----|--------------|
| `backup.sh` | Henter databasen fra lokalserveren over SSH og sletter kopier, der er ældre end 14 dage |

## Sådan virker backup.sh

1. Venter op til 5 minutter på, at uret er synkroniseret med R2, fordi Pi Zero ikke har et batteriur. Ellers kan filnavnet få en forkert dato.
2. Logger ind på lokalserveren (192.168.20.10) som `easyboxbackup` med SSH-nøglen `~/.ssh/easybox_backup`. Nøglen er låst til kun at køre pg_dump.
3. Gemmer kopien i `~/backups` som `easybox_ÅÅÅÅ-MM-DD_TTMM.dump`. Filen gemmes kun, hvis den ikke er tom, ellers skrives "Backup fejlede".
4. Sletter kopier, der er ældre end 14 dage.

## Automatisk kørsel (cron)

cron starter scriptet hvert 15. minut (`*/15 * * * *`) og én gang, når Pi Zero'en starter (`@reboot`). Linjerne ligger i crontab'en på Pi Zero'en og kan ses med `crontab -l`.
