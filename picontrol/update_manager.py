"""Sicherer Updater fuer PiControl 01.

Der GitHub-Ordner picontrol/ wird in das Installationsverzeichnis
kopiert. Persoenliche Daten, Backups und Laufzeitdateien bleiben erhalten.
"""
from __future__ import annotations

import os
import shutil
import tempfile
import time
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

REPOSITORY = "FabioFasel/PiControl-01"
BRANCH = "main"
HERE = Path(__file__).resolve().parent

# Der Updater kann im Installationsordner oder in dessen picontrol/-Unterordner liegen.
PROJECT_ROOT = HERE.parent if HERE.name == "picontrol" else HERE
TARGET = PROJECT_ROOT
BACKUP_ROOT = PROJECT_ROOT / "backups"
ARCHIVE_URL = f"https://github.com/{REPOSITORY}/archive/refs/heads/{BRANCH}.zip"

PRESERVED_NAMES = {"settings.json", "chats.json.gz", "voices", "backups", "venv", "raven-venv"}
TRANSIENT_NAMES = {".lgd-nfy0", ".lgd.nfy0", "__pycache__"}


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
    if not found or not (staging / "picontrol_gui.py").is_file():
        raise RuntimeError("Das GitHub-Archiv enthaelt keinen gueltigen picontrol/-Programmordner.")


def _backup_ignore(directory, names):
    ignored = set(names) & (PRESERVED_NAMES | TRANSIENT_NAMES)
    ignored.update(name for name in names if name.startswith("picontrol-update-"))
    return ignored


def _overlay_files(staging: Path, target: Path, rollback: Path) -> None:
    """Installiert Dateien einzeln; bei Fehlern werden ueberschriebene Dateien restauriert."""
    installed = []
    try:
        for source in sorted(staging.rglob("*")):
            if not source.is_file():
                continue
            relative = source.relative_to(staging)
            if relative.parts[0] in PRESERVED_NAMES or relative.parts[0] in TRANSIENT_NAMES:
                continue
            destination = target / relative
            destination.parent.mkdir(parents=True, exist_ok=True)
            if destination.exists() and destination.is_file():
                saved = rollback / relative
                saved.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(destination, saved)
            else:
                installed.append((destination, None))
            fd, temporary_name = tempfile.mkstemp(prefix=".picontrol-file-", dir=destination.parent)
            os.close(fd)
            temporary = Path(temporary_name)
            try:
                shutil.copy2(source, temporary)
                os.replace(temporary, destination)
            finally:
                temporary.unlink(missing_ok=True)
            if destination not in [item[0] for item in installed]:
                installed.append((destination, rollback / relative))
    except Exception:
        for destination, saved in reversed(installed):
            if saved is None:
                destination.unlink(missing_ok=True)
            elif saved.exists():
                shutil.copy2(saved, destination)
        raise


def perform_update(progress=None):
    """Laedt, sichert und aktualisiert die Programmdateien im Installationsordner."""
    if not TARGET.is_dir():
        raise RuntimeError(f"Der Installationsordner fehlt: {TARGET}")

    _report(progress, "Verbindung zu GitHub wird hergestellt …", 5)
    with tempfile.TemporaryDirectory(prefix="picontrol-update-", dir=PROJECT_ROOT) as temp_name:
        temp = Path(temp_name)
        archive_path = temp / "source.zip"
        staging = temp / "picontrol"
        rollback = temp / "rollback"
        request = urllib.request.Request(
            ARCHIVE_URL,
            headers={"User-Agent": "PiControl-01-Updater", "Accept": "application/vnd.github+json"},
        )
        _report(progress, "Neue Programmdateien werden heruntergeladen …", 15)
        with urllib.request.urlopen(request, timeout=60) as response, archive_path.open("wb") as output:
            total = int(response.headers.get("Content-Length", "0") or 0)
            received = 0
            while True:
                block = response.read(256 * 1024)
                if not block:
                    break
                output.write(block)
                received += len(block)
                pct = 15 + int(30 * received / total) if total else 30
                _report(progress, "Programmdateien werden heruntergeladen …", pct)

        _report(progress, "Archiv wird geprueft …", 48)
        _safe_extract_picontrol(archive_path, staging)

        BACKUP_ROOT.mkdir(parents=True, exist_ok=True)
        stamp = time.strftime("%Y-%m-%d_%H-%M-%S")
        backup = BACKUP_ROOT / f"picontrol_{stamp}"
        _report(progress, "Sicherung wird erstellt …", 58)
        shutil.copytree(TARGET, backup, ignore=_backup_ignore)
        rollback.mkdir()

        _report(progress, "Programmdateien werden aktualisiert …", 75)
        _overlay_files(staging, TARGET, rollback)

        _report(progress, "Update installiert. PiControl startet neu …", 100)
        return str(backup)
