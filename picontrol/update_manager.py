"""Sicherer Updater fuer PiControl 01.

Aktualisiert ausschliesslich den Ordner picontrol/ aus dem GitHub-Branch main.
Vor dem Austausch wird eine vollstaendige Sicherung angelegt.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

REPOSITORY = "FabioFasel/PiControl-01"
BRANCH = "main"
TARGET = Path(__file__).resolve().parent
BACKUP_ROOT = TARGET.parent / "backups"
ARCHIVE_URL = f"https://github.com/{REPOSITORY}/archive/refs/heads/{BRANCH}.zip"


def _report(callback, message, percent):
    if callback:
        callback(message, max(0, min(100, int(percent))))


def _safe_extract_picontrol(archive_path: Path, staging: Path) -> None:
    prefix = f"{REPOSITORY.split('/')[-1]}-{BRANCH}/picontrol/"
    found = False
    with zipfile.ZipFile(archive_path) as archive:
        for info in archive.infolist():
            name = info.filename.replace("\\", "/")
            if not name.startswith(prefix):
                continue
            relative = PurePosixPath(name[len(prefix):])
            if not relative.parts:
                continue
            if relative.is_absolute() or any(part in ("..", "") for part in relative.parts):
                raise RuntimeError("Das Update-Archiv enthaelt einen ungueltigen Dateipfad.")
            # Keine symbolischen Links aus einem fremden ZIP uebernehmen.
            mode = (info.external_attr >> 16) & 0o170000
            if mode == 0o120000:
                raise RuntimeError("Das Update-Archiv enthaelt einen nicht erlaubten symbolischen Link.")
            destination = staging.joinpath(*relative.parts)
            destination.parent.mkdir(parents=True, exist_ok=True)
            if info.is_dir():
                destination.mkdir(parents=True, exist_ok=True)
            else:
                with archive.open(info) as src, destination.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
                found = True
    if not found:
        raise RuntimeError("Im GitHub-Archiv wurde kein Ordner picontrol/ gefunden.")
    if not (staging / "picontrol_gui.py").is_file():
        raise RuntimeError("Die heruntergeladene Version enthaelt keine picontrol_gui.py.")


def _preserve_local_data(current: Path, staging: Path) -> None:
    """Persoenliche Einstellungen, Chatverlauf und Sprachdateien bleiben erhalten."""
    for name in ("settings.json", "chats.json.gz", "voices"):
        source = current / name
        destination = staging / name
        if not source.exists() or destination.exists():
            continue
        if source.is_dir():
            shutil.copytree(source, destination, symlinks=False)
        else:
            shutil.copy2(source, destination)


def perform_update(progress=None):
    """Laedt, sichert und ersetzt picontrol/. Gibt den Backup-Pfad zurueck."""
    parent = TARGET.parent
    if not TARGET.is_dir():
        raise RuntimeError(f"Der Programmordner fehlt: {TARGET}")
    _report(progress, "Verbindung zu GitHub wird hergestellt …", 5)

    with tempfile.TemporaryDirectory(prefix="picontrol-update-", dir=TARGET.parent) as temp_name:
        temp = Path(temp_name)
        archive_path = temp / "source.zip"
        staging = temp / "picontrol"
        request = urllib.request.Request(
            ARCHIVE_URL,
            headers={"User-Agent": "PiControl-01-Updater", "Accept": "application/vnd.github+json"},
        )
        _report(progress, "Neue Programmdateien werden heruntergeladen …", 15)
        with urllib.request.urlopen(request, timeout=60) as response, archive_path.open("wb") as output:
            total = int(response.headers.get("Content-Length", "0") or 0)
            received = 0
            while True:
                block = response.read(1024 * 256)
                if not block:
                    break
                output.write(block)
                received += len(block)
                pct = 15 + int(30 * received / total) if total else 30
                _report(progress, "Programmdateien werden heruntergeladen …", pct)

        _report(progress, "Archiv wird geprüft …", 48)
        _safe_extract_picontrol(archive_path, staging)
        _preserve_local_data(TARGET, staging)

        BACKUP_ROOT.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y-%m-%d_%H-%M-%S")
        backup = BACKUP_ROOT / f"picontrol_{stamp}"
        _report(progress, "Sicherung der installierten Version wird erstellt …", 58)
        shutil.copytree(TARGET, backup, symlinks=False)

        old = parent / f".picontrol_old_{stamp}"
        replaced = False
        try:
            _report(progress, "Programmdateien werden ausgetauscht …", 75)
            TARGET.rename(old)
            staging.rename(TARGET)
            replaced = True
            shutil.rmtree(old, ignore_errors=True)
        except Exception:
            if replaced and TARGET.exists():
                shutil.rmtree(TARGET, ignore_errors=True)
            if old.exists() and not TARGET.exists():
                old.rename(TARGET)
            raise

        # Archiv und temporaere Dateien vor dem Dienstneustart entfernen.
        # systemd beendet beim Neustart auch Kindprozesse des GUI-Dienstes.
        shutil.rmtree(temp, ignore_errors=True)
        _report(progress, "Neustart von PiControl wird vorbereitet …", 92)
        time.sleep(0.5)  # Gibt dem GUI-Hauptthread Zeit, den Status sichtbar zu zeichnen.
        # Der GUI-Dienst laeuft unter demselben Benutzer. sudoers erlaubt nur
        # genau diesen einen systemd-Neustart.
        result = subprocess.run(
            ["sudo", "-n", "/usr/bin/systemctl", "restart", "picontrol.service"],
            capture_output=True, text=True, timeout=25,
        )
        if result.returncode != 0:
            # Wenn der Neustart nicht angestossen werden konnte, alte Version
            # aus dem Backup wiederherstellen.
            failed = parent / f".picontrol_failed_{stamp}"
            if TARGET.exists():
                TARGET.rename(failed)
            shutil.copytree(backup, TARGET)
            shutil.rmtree(failed, ignore_errors=True)
            detail = (result.stderr or result.stdout or "Unbekannter systemd-Fehler").strip()
            raise RuntimeError(f"Neustart fehlgeschlagen. Alte Version wiederhergestellt. {detail[:300]}")

        _report(progress, "Update abgeschlossen. PiControl startet neu …", 100)
        return str(backup)
