#!/bin/bash
# Henter en kopi af EasyBox databasen fra lokalserveren (pull over SSH).

# Vent op til 5 minutter på at uret er synkroniseret med R2,
# så backuppen får den rigtige dato i filnavnet.
for i in $(seq 30); do
    [ "$(timedatectl show -p NTPSynchronized --value)" = yes ] && break
    sleep 10
done

MAPPE="$HOME/backups"
FIL="$MAPPE/easybox_$(date +%Y-%m-%d_%H%M).dump"
mkdir -p "$MAPPE"

if ssh -i "$HOME/.ssh/easybox_backup" -o BatchMode=yes easyboxbackup@192.168.20.10 > "$FIL.tmp" && [ -s "$FIL.tmp" ]; then
    mv "$FIL.tmp" "$FIL"
    echo "$(date) Backup gemt: $FIL"
else
    rm -f "$FIL.tmp"
    echo "$(date) Backup fejlede" >&2
    exit 1
fi

# Slet backups der er ældre end 14 dage
find "$MAPPE" -name "easybox_*.dump" -mtime +14 -delete
