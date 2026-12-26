# PiControl 01

**Control More. Do More.**

PiControl 01 ist eine grafische Steuerzentrale für den Raspberry Pi. Das Projekt verbindet die Bedienung von Uhr, Stoppuhr, Timer, Wecker, Lautstärke, Display-Helligkeit, WLAN und RavenAI in einer Touch-Oberfläche.

## Dokumentation

Die vollständige Installations-, Einrichtungs- und Update-Anleitung findest du hier:

- [MANUAL.md – Schritt-für-Schritt-Anleitung](MANUAL.md)

## Update-Funktion

Unter **Optionen → System** zeigt PiControl die installierte Version an. Über **Nach Updates suchen** wird die Version auf GitHub geprüft. Wenn eine neuere Version vorhanden ist, wird der Programmordner `picontrol/` gesichert und aktualisiert. Währenddessen sperrt ein Vollbild-Overlay die Bedienung. Anschließend wird `picontrol.service` neu gestartet.

Persönliche Einstellungen, gespeicherte RavenAI-Chats und lokale Sprachdateien werden beim Update übernommen. Der Update-Mechanismus benötigt die in der Anleitung beschriebene eingeschränkte sudoers-Berechtigung für den Neustart des PiControl-Dienstes.

## Projektstruktur

```text
picontrol/
├── picontrol_gui.py
├── raven_core.py
├── wetter.py
├── update_manager.py
├── VERSION
└── pi_control_logo.png
```

## Version

Aktuelle Programmversion: **1.0.2**

Bei einer neuen Veröffentlichung muss `picontrol/VERSION` erhöht und zusammen mit dem Programmcode auf dem Branch `main` veröffentlicht werden.
