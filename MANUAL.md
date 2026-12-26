# PiControl 01 – Installation, Updates und Fehlerbehebung

Diese Anleitung beschreibt die Einrichtung von PiControl 01 auf einem Raspberry Pi sowie den geplanten Update-Ablauf über **Optionen → System → Nach Updates suchen**.

> **Wichtiger Hinweis zum Repository:** Der öffentliche Branch `main` enthält zum Zeitpunkt dieser Anleitung noch nicht den Programmordner `picontrol/`. Die Update-Funktion kann daher erst funktionieren, wenn der vollständige Programmcode dort veröffentlicht ist. Die GUI-Integration muss außerdem an die tatsächliche GUI-Struktur angepasst werden.

## 1. Voraussetzungen

- Raspberry Pi mit Raspberry Pi OS
- Internetverbindung
- Benutzerkonto mit normalem Benutzerzugang (Beispiel: `fabio`)
- PiControl-Projektdateien
- Python und die für PiControl benötigten Pakete

Alle Befehle mit `fabio` sind Beispiele. Ersetze `fabio` durch deinen Linux-Benutzernamen. Prüfe deinen Namen mit:

```bash
whoami
```

## 2. System aktualisieren und Werkzeuge installieren

```bash
sudo apt update
sudo apt full-upgrade -y
sudo apt install -y git rsync python3 python3-venv
```

## 3. Projektverzeichnis

In dieser Anleitung wird folgender Installationspfad verwendet:

```text
/home/fabio/PiControl
```

Lege ihn bei Bedarf an:

```bash
mkdir -p /home/fabio/PiControl
```

Der erwartete Aufbau ist:

```text
/home/fabio/PiControl/
├── picontrol_gui.py
├── picontrol/
├── raven-venv/
├── update_picontrol.sh
└── backups/
```

Die virtuelle Umgebung und lokale Dateien liegen außerhalb von `picontrol/` und werden vom Update nicht ersetzt.

## 4. Automatischen GUI-Start mit systemd einrichten

Erstelle die Service-Datei:

```bash
sudo nano /etc/systemd/system/picontrol.service
```

Inhalt (ersetze **alle** Vorkommen von `fabio` durch deinen Benutzernamen; passe die UID in `XDG_RUNTIME_DIR` an):

```ini
[Unit]
Description=PiControl GUI Service
After=network-online.target lightdm.service sound.target
Wants=network-online.target

[Service]
Type=simple
User=fabio
WorkingDirectory=/home/fabio/PiControl
Environment=DISPLAY=:0
Environment=XAUTHORITY=/home/fabio/.Xauthority
Environment=XDG_RUNTIME_DIR=/run/user/1000
Environment=LG_WD=/tmp
ExecStart=/home/fabio/raven-venv/bin/python /home/fabio/PiControl/picontrol_gui.py
Restart=always
RestartSec=3

[Install]
WantedBy=graphical.target
```

Service laden und Autostart aktivieren:

```bash
sudo systemctl daemon-reload
sudo systemctl enable picontrol.service
sudo systemctl start picontrol.service
```

Status prüfen:

```bash
systemctl status picontrol.service
journalctl -u picontrol.service -n 100 --no-pager
```

## 5. Update-Verzeichnis von GitHub einrichten

Das Update verwendet eine separate lokale Kopie des Repositories. Sie liegt bewusst außerhalb des aktiven Programmordners.

```bash
git clone --depth 1 --filter=blob:none --sparse \
  https://github.com/FabioFasel/PiControl-01.git \
  /home/fabio/PiControl-01

git -C /home/fabio/PiControl-01 sparse-checkout set picontrol
```

Nach dem Veröffentlichen des Programmordners muss diese Quelle vorhanden sein:

```text
/home/fabio/PiControl-01/picontrol/
```

Wenn Git meldet, dass der Pfad `picontrol` nicht existiert, ist der Programmcode noch nicht im Repository veröffentlicht. Nicht mit einem leeren Zielordner fortfahren.

## 6. Update-Skript installieren

Erstelle:

```bash
nano /home/fabio/PiControl/update_picontrol.sh
```

Inhalt:

```bash
#!/usr/bin/env bash
set -Eeuo pipefail

REPO="/home/fabio/PiControl-01"
SOURCE="$REPO/picontrol"
TARGET="/home/fabio/PiControl/picontrol"
BACKUP="/home/fabio/PiControl/backups"
BRANCH="main"

echo "PiControl-Update wird vorbereitet ..."

if [[ ! -d "$REPO/.git" ]]; then
    echo "Fehler: Repository fehlt: $REPO" >&2
    exit 1
fi

git -C "$REPO" fetch origin "$BRANCH"
git -C "$REPO" reset --hard "origin/$BRANCH"

if [[ ! -d "$SOURCE" ]] || [[ -z "$(find "$SOURCE" -mindepth 1 -maxdepth 1 -print -quit)" ]]; then
    echo "Fehler: GitHub enthält keinen picontrol-Programmordner." >&2
    exit 1
fi

mkdir -p "$BACKUP"
STAMP=$(date +%Y-%m-%d_%H-%M-%S)

if [[ -d "$TARGET" ]]; then
    cp -a "$TARGET" "$BACKUP/picontrol_$STAMP"
fi

mkdir -p "$TARGET"
rsync -a --delete "$SOURCE/" "$TARGET/"
chown -R "$(id -un):$(id -gn)" "$TARGET"

echo "Dateien aktualisiert. Starte PiControl neu ..."
sudo -n /usr/bin/systemctl restart picontrol.service
echo "Update abgeschlossen."
```

Speichern, ausführbar machen:

```bash
chmod +x /home/fabio/PiControl/update_picontrol.sh
```

**Achtung:** Das Skript geht davon aus, dass der Benutzer, der es startet, Eigentümer von `/home/fabio/PiControl/picontrol` ist. Es sichert den vorhandenen Ordner vor dem Ersetzen. Nur der Unterordner `picontrol/` wird synchronisiert; `picontrol_gui.py`, die virtuelle Umgebung und andere Dateien bleiben unberührt.

## 7. Neustart-Berechtigung für den Dienst

Das GUI soll nicht als Administrator laufen. Nur der gezielte Neustart des PiControl-Dienstes wird freigegeben.

Datei mit dem sicheren Editor öffnen:

```bash
sudo visudo -f /etc/sudoers.d/picontrol-update
```

Eintragen (Benutzernamen anpassen):

```text
fabio ALL=(root) NOPASSWD: /usr/bin/systemctl restart picontrol.service
```

Berechtigung testen:

```bash
sudo -n /usr/bin/systemctl restart picontrol.service
```

Wenn der Befehl ohne Passwortabfrage und ohne Fehlermeldung ausgeführt wird, ist die Berechtigung eingerichtet.

## 8. Update-Ablauf im GUI

Die vorgesehene GUI-Integration befindet sich unter **Optionen → System**:

- Anzeige der installierten Version
- Schaltfläche **Nach Updates suchen**
- Vergleich der installierten Version mit dem aktuellen Stand des Branches `main`
- Modales Vollbild-Overlay während des Vorgangs; Eingaben im restlichen GUI sind gesperrt
- Statusmeldungen für Prüfung, Download, Sicherung, Dateiübernahme und Neustart
- Bei Fehlern bleibt das Backup erhalten und die Fehlermeldung wird angezeigt

Der Update-Prozess muss in einem Hintergrund-Thread laufen, damit die GUI während des Downloads nicht einfriert. GUI-Elemente dürfen nur über den GUI-Hauptthread aktualisiert werden.

**Die GUI-Integration ist noch nicht Bestandteil dieser Anleitung:** Sie muss in die konkrete GUI-Klasse und das vorhandene Design eingebaut werden. Keine fremden Beispiel-Widgets blind in `picontrol_gui.py` kopieren.

## 9. Versionierung

Empfohlen wird eine zentrale Versionsdatei im Repository, zum Beispiel:

```text
picontrol/VERSION
```

Darin steht eine Versionsnummer, beispielsweise:

```text
1.0.0
```

Die installierte Version wird aus `/home/fabio/PiControl/picontrol/VERSION` gelesen. Die verfügbare Version wird aus dem GitHub-Branch geladen. Für stabile Veröffentlichungen sind Git-Tags wie `v1.0.0`, `v1.1.0` und `v1.2.0` besser geeignet als ein ungeprüftes automatisches Update von jedem Commit auf `main`.

## 10. Dienst verwalten

PiControl starten:

```bash
sudo systemctl start picontrol.service
```

PiControl stoppen:

```bash
sudo systemctl stop picontrol.service
```

PiControl neu starten:

```bash
sudo systemctl restart picontrol.service
```

Autostart aktivieren:

```bash
sudo systemctl enable picontrol.service
```

Autostart deaktivieren:

```bash
sudo systemctl disable picontrol.service
```

Status und Logs:

```bash
systemctl status picontrol.service
journalctl -u picontrol.service -f
```

## 11. Fehlerbehebung

### Update meldet, dass `picontrol/` fehlt

Prüfe, ob der Ordner im GitHub-Repository veröffentlicht wurde:

```bash
ls -la /home/fabio/PiControl-01/picontrol
```

### Dienst startet nach dem Update nicht

```bash
systemctl status picontrol.service
journalctl -u picontrol.service -n 100 --no-pager
```

### Neustart meldet fehlende Berechtigung

Prüfe die sudoers-Datei erneut:

```bash
sudo visudo -c
sudo -l -U fabio
```

### Backup wiederherstellen

Stoppe zunächst den Dienst:

```bash
sudo systemctl stop picontrol.service
```

Zeige die vorhandenen Backups:

```bash
ls -lt /home/fabio/PiControl/backups
```

Ersetze `DATUM` durch den gewünschten Backup-Namen:

```bash
mv /home/fabio/PiControl/picontrol /home/fabio/PiControl/picontrol_failed
cp -a /home/fabio/PiControl/backups/picontrol_DATUM /home/fabio/PiControl/picontrol
sudo chown -R fabio:fabio /home/fabio/PiControl/picontrol
sudo systemctl start picontrol.service
```

## 12. Sicherheitshinweise

- PiControl nicht als root starten.
- Nur den notwendigen systemd-Neustart über sudoers freigeben.
- Das Update-Skript niemals ausführen, bevor die GitHub-Quelle geprüft wurde.
- Lokale Konfigurationen und persönliche Daten außerhalb von `picontrol/` ablegen.
- Vor jedem Update ein Backup erstellen.
- Updates zunächst auf einem Testgerät prüfen.
