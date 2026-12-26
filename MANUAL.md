# PiControl 01 – Installations- und Update-Handbuch

Diese Anleitung erklärt die Einrichtung von PiControl 01 auf einem Raspberry Pi. Sie ist bewusst Schritt für Schritt geschrieben. Befehle können direkt in ein Terminal kopiert werden.

## 1. Voraussetzungen

- Raspberry Pi mit Raspberry Pi OS
- Internetverbindung
- Ein normaler Linux-Benutzer (in den Beispielen heißt er `fabio`)
- Die PiControl-Projektdateien aus diesem Repository

**Wichtig:** Ersetze in allen Befehlen und Dateiinhalten `fabio` durch deinen eigenen Linux-Benutzernamen.

Benutzernamen anzeigen:

```bash
whoami
```

Die UID anzeigen (für `XDG_RUNTIME_DIR`):

```bash
id -u
```

## 2. Raspberry Pi vorbereiten

System aktualisieren:

```bash
sudo apt update
sudo apt full-upgrade -y
```

Benötigte Werkzeuge installieren:

```bash
sudo apt install -y python3 python3-venv git curl unzip rsync
```

## 3. Ordnerstruktur

PiControl verwendet diesen Installationspfad:

```text
/home/fabio/PiControl/
├── picontrol_gui.py       # Startdatei für systemd
├── picontrol/             # Programmdateien, die aktualisiert werden
│   ├── picontrol_gui.py
│   ├── raven_core.py
│   ├── wetter.py
│   ├── update_manager.py
│   ├── VERSION
│   └── pi_control_logo.png
└── backups/               # automatische Sicherungen

Die virtuelle Python-Umgebung liegt in dieser Installation separat unter
`/home/fabio/raven-venv/`.

Der Update-Mechanismus ersetzt ausschließlich den Ordner `picontrol/`. Die Startdatei `/home/fabio/PiControl/picontrol_gui.py`, die virtuelle Umgebung und andere Dateien außerhalb dieses Ordners werden nicht überschrieben.

Ordner anlegen:

```bash
mkdir -p /home/fabio/PiControl/picontrol
mkdir -p /home/fabio/PiControl/backups
```

## 4. Programmdateien erstmalig herunterladen

Diesen Schritt brauchst du bei einer neuen Installation oder wenn du die Update-Funktion zum ersten Mal einrichtest.

```bash
cd /tmp
curl -L https://github.com/FabioFasel/PiControl-01/archive/refs/heads/main.zip -o PiControl-01-main.zip
unzip -q -o PiControl-01-main.zip
```

Programmdateien in den Installationsordner kopieren:

```bash
mkdir -p /home/fabio/PiControl/picontrol
rsync -a /tmp/PiControl-01-main/picontrol/ /home/fabio/PiControl/picontrol/
```

Wenn dort bereits eine ältere Installation liegt, erstelle vorher eine Sicherung:

```bash
mkdir -p /home/fabio/PiControl/backups
cp -a /home/fabio/PiControl/picontrol \
  /home/fabio/PiControl/backups/picontrol_vor_ersteinrichtung_$(date +%Y-%m-%d_%H-%M-%S)
```

**Achtung:** Der manuelle Kopierschritt ist für die erste Einrichtung gedacht. Für spätere Updates bitte die Schaltfläche im GUI verwenden. Sie sichert und übernimmt die persönlichen Dateien automatisch.

## 5. Startdatei für das GUI

Die systemd-Konfiguration startet `/home/fabio/PiControl/picontrol_gui.py`. Diese Datei ist ein kleiner Starter, der das eigentliche GUI aus dem Unterordner lädt.

Wenn du bereits eine funktionierende Startdatei hast, behalte sie bei. Nur wenn sie fehlt, kannst du sie so erstellen:

```bash
nano /home/fabio/PiControl/picontrol_gui.py
```

Inhalt:

```python
#!/usr/bin/env python3
import sys
from pathlib import Path
import tkinter as tk

APP_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(APP_DIR / "picontrol"))

from picontrol_gui import App

root = tk.Tk()
App(root)
root.mainloop()
```

Speichern und ausführbar machen:

```bash
chmod +x /home/fabio/PiControl/picontrol_gui.py
```

## 6. Python-Umgebung

Wenn deine Installation bereits die virtuelle Umgebung `/home/fabio/raven-venv` verwendet, behalte sie bei.

Falls du eine neue Umgebung anlegen musst:

```bash
python3 -m venv /home/fabio/raven-venv
/home/fabio/raven-venv/bin/pip install --upgrade pip
/home/fabio/raven-venv/bin/pip install numpy requests faster-whisper pillow
```

Die Installation von `faster-whisper` kann auf einem Raspberry Pi je nach Betriebssystem und verfügbarer ARM64-Version länger dauern. Wenn deine bestehende RavenAI-Umgebung bereits funktioniert, installiere die Pakete nicht erneut.

## 7. Automatischen GUI-Start mit systemd einrichten

Service-Datei erstellen:

```bash
sudo nano /etc/systemd/system/picontrol.service
```

Folgenden Inhalt einfügen. Ersetze `fabio` und passe `XDG_RUNTIME_DIR` an die UID aus Schritt 1 an:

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

Datei speichern, systemd neu laden und Autostart aktivieren:

```bash
sudo systemctl daemon-reload
sudo systemctl enable picontrol.service
sudo systemctl start picontrol.service
```

Status kontrollieren:

```bash
systemctl status picontrol.service
```

Protokoll anzeigen:

```bash
journalctl -u picontrol.service -n 100 --no-pager
```

## 8. Berechtigung für den Update-Neustart einrichten

PiControl läuft als normaler Benutzer. Für das Update benötigt es nur die Berechtigung, genau den PiControl-Dienst neu zu starten.

Sichere sudoers-Datei mit `visudo` öffnen:

```bash
sudo visudo -f /etc/sudoers.d/picontrol-update
```

Diese Zeile eintragen (Benutzername anpassen):

```text
fabio ALL=(root) NOPASSWD: /usr/bin/systemctl restart picontrol.service
```

Datei speichern und Berechtigungen prüfen:

```bash
sudo chmod 0440 /etc/sudoers.d/picontrol-update
sudo visudo -c
```

Neustart-Berechtigung testen:

```bash
sudo -n /usr/bin/systemctl restart picontrol.service
```

Wenn der Befehl ohne Passwortabfrage ausgeführt wird, ist die Berechtigung eingerichtet.

## 9. Update-Funktion im GUI verwenden

Öffne im PiControl-GUI:

1. **Optionen** auswählen.
2. Den Reiter **System** öffnen.
3. Die installierte Versionsnummer wird angezeigt.
4. Auf **Nach Updates suchen** drücken.

Wenn eine neuere Version vorhanden ist, läuft das Update automatisch:

- Das GUI zeigt ein Vollbild-Overlay.
- Die Bedienung des restlichen GUI wird währenddessen gesperrt.
- PiControl lädt das GitHub-Archiv herunter.
- Das Archiv wird geprüft.
- Der vorhandene Ordner `picontrol/` wird nach `/home/fabio/PiControl/backups/` gesichert.
- Die neuen Programmdateien werden übernommen.
- `picontrol.service` wird neu gestartet.

Währenddessen den Raspberry Pi nicht ausschalten und die Stromversorgung nicht trennen.

Wenn keine neuere Version verfügbar ist, erscheint eine entsprechende Meldung. Wenn ein Fehler auftritt, wird das Overlay geschlossen und eine Fehlermeldung angezeigt. Die vorherige Sicherung bleibt erhalten.

## 10. Welche persönlichen Daten bleiben erhalten?

Der Updater aktualisiert nur `/home/fabio/PiControl/picontrol/`. Vor dem Austausch wird eine vollständige Sicherung dieses Ordners erstellt.

Zusätzlich übernimmt der Updater diese persönlichen Dateien aus der alten Installation in die neue:

- `settings.json` – persönliche Einstellungen
- `chats.json.gz` – gespeicherte RavenAI-Chats
- `voices/` – lokal gespeicherte Sprachdateien

Die Startdatei, die Python-Umgebung und Dateien außerhalb von `picontrol/` werden nicht verändert.

## 11. Version für eine neue Veröffentlichung erhöhen

Die Versionsnummer liegt in:

```text
picontrol/VERSION
```

Datei bearbeiten:

```bash
nano picontrol/VERSION
```

Beispiel:

```text
1.0.2
```

Bei jeder Veröffentlichung mit neuen Programmänderungen muss diese Nummer erhöht und zusammen mit dem Code auf den Branch `main` hochgeladen werden. Das GUI vergleicht die installierte Nummer mit dieser Datei auf GitHub.

Empfohlene Schreibweise: `Hauptversion.Nebenversion.Korrektur`, zum Beispiel `1.0.2`.

## 12. Dienst verwalten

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

Status prüfen:

```bash
systemctl status picontrol.service
```

Live-Protokoll anzeigen:

```bash
journalctl -u picontrol.service -f
```

## 13. Backup wiederherstellen

Wenn nach einem Update ein Problem auftritt, kannst du die vorherige Version wiederherstellen.

Dienst stoppen:

```bash
sudo systemctl stop picontrol.service
```

Vorhandene Sicherungen anzeigen:

```bash
ls -lt /home/fabio/PiControl/backups
```

Den Namen der gewünschten Sicherung notieren. Danach `DATUM` im folgenden Befehl ersetzen:

```bash
mv /home/fabio/PiControl/picontrol /home/fabio/PiControl/picontrol_fehlerhaft
cp -a /home/fabio/PiControl/backups/picontrol_DATUM /home/fabio/PiControl/picontrol
sudo chown -R fabio:fabio /home/fabio/PiControl/picontrol
sudo systemctl start picontrol.service
```

## 14. Fehlerbehebung

### Das GUI startet nicht

```bash
systemctl status picontrol.service
journalctl -u picontrol.service -n 100 --no-pager
```

### GitHub ist nicht erreichbar

Prüfe die Internetverbindung:

```bash
ping -c 4 github.com
```

### Die Update-Neustart-Berechtigung funktioniert nicht

```bash
sudo visudo -c
sudo -l -U fabio
```

Kontrolliere, ob die Zeile in `/etc/sudoers.d/picontrol-update` den richtigen Benutzernamen und den vollständigen Pfad zu `systemctl` enthält.

### Der Update-Ordner oder das Update-Modul fehlt

```bash
ls -la /home/fabio/PiControl/picontrol
```

Es müssen mindestens `picontrol_gui.py`, `raven_core.py`, `wetter.py`, `update_manager.py` und `VERSION` vorhanden sein.

## 15. Sicherheitshinweise

- PiControl nicht als root starten.
- Nur den einzelnen Dienst-Neustart in sudoers freigeben.
- Keine unbekannten Dateien oder Skripte mit Administratorrechten ausführen.
- Die automatische Update-Funktion nur mit dem offiziellen Repository verwenden.
- Vor manuellen Dateiänderungen immer eine Sicherung erstellen.
- Die Stromversorgung während eines Updates nicht unterbrechen.
