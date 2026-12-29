"""Sicherer Updater für PiControl 01.

Der GitHub-Ordner picontrol/ wird in das Installationsverzeichnis
kopiert. Persönliche Daten, Backups und Laufzeitdateien bleiben erhalten.
"""
from __future__ import annotations

import json
import os
import shutil
import tempfile
import time
import urllib.error
import urllib.request
import zipfile
from pathlib import Path, PurePosixPath

REPOSITORY = "FabioFasel/PiControl-01"
BRANCH = "main"
HERE = Path(__file__).resolve().parent


PROJECT_ROOT = HERE.parent if HERE.name == "picontrol" else HERE
TARGET = PROJECT_ROOT
BACKUP_ROOT = PROJECT_ROOT / "backups"
ARCHIVE_URL = f"https://github.com/{REPOSITORY}/archive/refs/heads/{BRANCH}.zip"

PRESERVED_NAMES = {"settings.json", "chats.json.gz", "voices", "backups", "venv", "raven-venv"}
TRANSIENT_NAMES = {".lgd-nfy0", ".lgd.nfy0", "__pycache__"}


OLLAMA_API = "http://127.0.0.1:11434"
_RETRYABLE_HTTP = {408, 429, 500, 502, 503, 504}


def _open_with_retry(request, timeout: float, attempts: int = 3):
    """Open a GitHub URL with bounded retries for transient network/server failures."""
    last_error = None
    for attempt in range(max(1, attempts)):
        try:
            return urllib.request.urlopen(request, timeout=timeout)
        except urllib.error.HTTPError as exc:
            if exc.code not in _RETRYABLE_HTTP:
                raise
            last_error = exc
        except (urllib.error.URLError, TimeoutError, ConnectionError, OSError) as exc:
            last_error = exc
        if attempt + 1 < max(1, attempts):
            time.sleep(0.8 * (attempt + 1))
    raise RuntimeError(f"GitHub konnte nach mehreren Versuchen nicht erreicht werden: {last_error}") from last_error


def _download_archive(request, destination: Path, timeout: float = 60.0) -> int:
    """Download the complete archive; discard partial files and retry interrupted transfers."""
    last_error = None
    for attempt in range(3):
        destination.unlink(missing_ok=True)
        try:
            with _open_with_retry(request, timeout=timeout, attempts=2) as response:
                expected = int(response.headers.get("Content-Length", "0") or 0)
                received = 0
                with destination.open("wb") as output:
                    while True:
                        block = response.read(256 * 1024)
                        if not block:
                            break
                        output.write(block)
                        received += len(block)
                if expected and received != expected:
                    raise RuntimeError(
                        f"Der Download war unvollständig ({received} von {expected} Bytes)."
                    )
                if received < 1024:
                    raise RuntimeError("GitHub hat ein leeres oder unvollständiges Update-Archiv geliefert.")
                return received
        except Exception as exc:
            last_error = exc
            destination.unlink(missing_ok=True)
            if attempt < 2:
                time.sleep(1.0 * (attempt + 1))
    raise RuntimeError(f"Das Update-Archiv konnte nicht vollständig geladen werden: {last_error}") from last_error


def _ollama_request(path: str, payload=None, timeout: float = 8.0):
    data = None
    headers = {"User-Agent": "PiControl-01-Updater"}
    method = "GET"
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")
        headers["Content-Type"] = "application/json"
        method = "POST"
    request = urllib.request.Request(
        f"{OLLAMA_API}{path}", data=data, headers=headers, method=method
    )
    with urllib.request.urlopen(request, timeout=timeout) as response:
        return response.read()


def stop_all_models(progress=None, wait_timeout: float = 25.0) -> int:
    """Unload every model currently held in memory by the local Ollama service."""
    try:
        raw = _ollama_request("/api/ps", timeout=5)
    except urllib.error.URLError as exc:
        reason = getattr(exc, "reason", exc)
        if isinstance(reason, ConnectionRefusedError) or "refused" in str(reason).lower():
            _report(progress, "Ollama is not running. No models are loaded.", 8)
            return 0
        raise RuntimeError(f"Could not check running Ollama models: {reason}") from exc
    except TimeoutError as exc:
        raise RuntimeError("Ollama did not answer while checking loaded models.") from exc

    try:
        active = json.loads(raw.decode("utf-8")).get("models", [])
    except (UnicodeDecodeError, json.JSONDecodeError, AttributeError) as exc:
        raise RuntimeError("Ollama returned an invalid list of loaded models.") from exc

    names = sorted({
        str(item.get("name") or item.get("model") or "").strip()
        for item in active if isinstance(item, dict)
    } - {""})

    if not names:
        _report(progress, "No Ollama models are loaded.", 8)
        return 0

    for index, name in enumerate(names):
        _report(progress, f"Stopping AI model {name}...", 6 + int(3 * (index + 1) / len(names)))
        try:
            _ollama_request("/api/generate", {"model": name, "keep_alive": 0}, timeout=30)
        except Exception as exc:
            raise RuntimeError(f"Could not stop Ollama model {name}: {exc}") from exc

    deadline = time.monotonic() + max(1.0, wait_timeout)
    while time.monotonic() < deadline:
        try:
            current = json.loads(_ollama_request("/api/ps", timeout=5).decode("utf-8"))
            remaining = current.get("models", [])
        except Exception as exc:
            raise RuntimeError(f"Could not verify that Ollama models were stopped: {exc}") from exc
        if not remaining:
            _report(progress, "All Ollama models have been stopped.", 10)
            return len(names)
        time.sleep(0.5)

    remaining_names = [
        str(item.get("name") or item.get("model") or "unknown")
        for item in remaining if isinstance(item, dict)
    ]
    raise RuntimeError("Ollama models are still using memory: " + ", ".join(remaining_names))


def _report(callback, message, percent):
    if callback:
        callback(message, max(0, min(100, int(percent))))


def _safe_extract_picontrol(archive_path: Path, staging: Path, archive_ref: str) -> None:
    # GitHub strips a leading "v" from the top-level folder in tag ZIP archives.
    folder_ref = archive_ref[1:] if archive_ref.lower().startswith("v") else archive_ref
    prefix = f"{REPOSITORY.split('/')[-1]}-{folder_ref}/picontrol/"
    found = False
    with zipfile.ZipFile(archive_path) as archive:
        bad_file = archive.testzip()
        if bad_file is not None:
            raise RuntimeError(f"Das Update-Archiv ist beschädigt (Datei: {bad_file}).")
        for info in archive.infolist():
            name = info.filename.replace("\\", "/")
            if not name.startswith(prefix):
                continue
            relative = PurePosixPath(name[len(prefix):])
            if not relative.parts:
                continue
            if relative.is_absolute() or any(part in ("..", "") for part in relative.parts):
                raise RuntimeError("Das Update-Archiv enthält einen ungültigen Dateipfad.")
            mode = (info.external_attr >> 16) & 0o170000
            if mode == 0o120000:
                raise RuntimeError("Das Update-Archiv enthält einen nicht erlaubten symbolischen Link.")
            destination = staging.joinpath(*relative.parts)
            destination.parent.mkdir(parents=True, exist_ok=True)
            if info.is_dir():
                destination.mkdir(parents=True, exist_ok=True)
            else:
                with archive.open(info) as src, destination.open("wb") as dst:
                    shutil.copyfileobj(src, dst)
                found = True
    if not found or not (staging / "picontrol_gui.py").is_file():
        raise RuntimeError("Das GitHub-Archiv enthält keinen gültigen picontrol/-Programmordner.")
    if archive_ref != BRANCH:
        version_file = staging / "VERSION"
        if not version_file.is_file():
            raise RuntimeError("Die VERSION-Datei fehlt im Update-Archiv.")
        expected = archive_ref[1:] if archive_ref.lower().startswith("v") else archive_ref
        actual = version_file.read_text(encoding="utf-8").strip()
        actual = actual[1:] if actual.lower().startswith("v") else actual
        if actual.lower() != expected.lower():
            raise RuntimeError(
                f"Versionsprüfung fehlgeschlagen: Release {expected}, Archiv enthält {actual or 'keine Version'}."
            )


def _backup_ignore(directory, names):
    ignored = set(names) & (PRESERVED_NAMES | TRANSIENT_NAMES)
    ignored.update(name for name in names if name.startswith("picontrol-update-"))
    return ignored


def _overlay_files(staging: Path, target: Path, rollback: Path) -> None:
    """Install files atomically and restore every touched path if any step fails."""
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
            saved = None
            if destination.exists():
                if not destination.is_file():
                    raise RuntimeError(f"Der Zielpfad ist keine normale Datei: {relative}")
                saved = rollback / relative
                saved.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(destination, saved)
            installed.append((destination, saved))

            fd, temporary_name = tempfile.mkstemp(prefix=".picontrol-file-", dir=destination.parent)
            os.close(fd)
            temporary = Path(temporary_name)
            try:
                shutil.copy2(source, temporary)
                os.replace(temporary, destination)
            finally:
                temporary.unlink(missing_ok=True)
    except Exception:
        for destination, saved in reversed(installed):
            if saved is None:
                destination.unlink(missing_ok=True)
            elif saved.exists():
                destination.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(saved, destination)
        raise

def perform_update(progress=None, ref=None):
    """Download and install the exact stable or pre-release tag selected by PiControl."""
    if not TARGET.is_dir():
        raise RuntimeError(f"Der Installationsordner fehlt: {TARGET}")

    archive_ref = str(ref or BRANCH).strip()
    if not archive_ref or any(not (char.isalnum() or char in "._-") for char in archive_ref):
        raise RuntimeError("The requested update tag is invalid.")
    archive_url = (
        f"https://github.com/{REPOSITORY}/archive/refs/tags/{archive_ref}.zip"
        if archive_ref != BRANCH else ARCHIVE_URL
    )
    _report(progress, "Verbindung zu GitHub wird hergestellt …", 5)
    with tempfile.TemporaryDirectory(prefix="picontrol-update-", dir=PROJECT_ROOT) as temp_name:
        temp = Path(temp_name)
        archive_path = temp / "source.zip"
        staging = temp / "picontrol"
        rollback = temp / "rollback"
        request = urllib.request.Request(
            archive_url,
            headers={"User-Agent": "PiControl-01-Updater", "Accept": "application/vnd.github+json"},
        )
        _report(progress, "Neue Programmdateien werden heruntergeladen …", 15)
        def report_download(message, percent):
            _report(progress, message, percent)

        _report(progress, "Programmdateien werden heruntergeladen …", 15)
        _download_archive(request, archive_path, timeout=75)
        _report(progress, "Programmdateien wurden vollständig geladen.", 45)

        _report(progress, "Archiv wird geprüft …", 48)
        _safe_extract_picontrol(archive_path, staging, archive_ref)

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
