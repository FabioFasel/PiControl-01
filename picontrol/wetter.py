"""Wetter-Modul fuer PiControl 01 / Raven.

Liegt direkt in /home/fabio/PiControl/wetter.py.
Kann sowohl eigenstaendig gestartet als auch von raven_core.py importiert werden.
"""
import json
from pathlib import Path

import requests

MODELL = "qwen2.5:1.5b"
WOHNORT = "Wünnewil"
LAND = "CH"
SETTINGS = Path(__file__).resolve().parent / "settings.json"   # Schluessel "ort" (vom GUI gesetzt)

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

WETTERBESCHREIBUNG = {
    0: "klarer Himmel",
    1: "überwiegend klar",
    2: "teilweise bewölkt",
    3: "bedeckt",
    45: "Nebel",
    48: "Nebel mit Reifbildung",
    51: "leichter Nieselregen",
    53: "mäßiger Nieselregen",
    55: "starker Nieselregen",
    56: "gefrierender Nieselregen",
    57: "starker gefrierender Nieselregen",
    61: "leichter Regen",
    63: "mäßiger Regen",
    65: "starker Regen",
    66: "gefrierender Regen",
    67: "starker gefrierender Regen",
    71: "leichter Schneefall",
    73: "mäßiger Schneefall",
    75: "starker Schneefall",
    77: "Schneegriesel",
    80: "leichte Regenschauer",
    81: "mäßige Regenschauer",
    82: "starke Regenschauer",
    85: "leichte Schneeschauer",
    86: "starke Schneeschauer",
    95: "Gewitter",
    96: "Gewitter mit leichtem Hagel",
    99: "Gewitter mit starkem Hagel",
}


def parse_ort(text):
    """'Paris, FR' -> ('Paris', 'FR'); sonst (text, Standard-Land)."""
    text = (text or "").strip()
    if "," in text:
        name, code = (p.strip() for p in text.rsplit(",", 1))
        if name and len(code) == 2 and code.isalpha():
            return name, code.upper()
    return text, LAND


def lade_ort():
    """Liest den Wetter-Standort aus settings.json; Fallback ist WOHNORT."""
    try:
        ort = str(json.loads(SETTINGS.read_text(encoding="utf-8")).get("ort") or "").strip()
    except Exception:
        ort = ""
    return parse_ort(ort or WOHNORT)


def standort_suchen(ort=None, land=None):
    if ort is None:
        ort, land = lade_ort()
    land = (land or LAND).upper()
    parameter = {
        "name": ort,
        "count": 10,
        "language": "de",
        "format": "json",
    }
    antwort = requests.get(GEOCODING_URL, params=parameter, timeout=15)
    antwort.raise_for_status()
    ergebnisse = antwort.json().get("results", [])
    standort = next(
        (e for e in ergebnisse if e.get("country_code") == land),
        ergebnisse[0] if ergebnisse else None,
    )
    if standort is None:
        raise ValueError(f"{ort} ({land}) wurde nicht gefunden.")
    return standort


def wetter_abrufen(latitude, longitude):
    parameter = {
        "latitude": latitude,
        "longitude": longitude,
        "current": (
            "temperature_2m,"
            "relative_humidity_2m,"
            "apparent_temperature,"
            "precipitation,"
            "rain,"
            "wind_speed_10m,"
            "weather_code"
        ),
        "timezone": "auto",
    }
    antwort = requests.get(WEATHER_URL, params=parameter, timeout=20)
    antwort.raise_for_status()
    return antwort.json()["current"]


def wetterdaten_erstellen(standort, wetter):
    code = wetter["weather_code"]
    beschreibung = WETTERBESCHREIBUNG.get(code, "unbekannte Wetterlage")
    return (
        f"Standort: {standort['name']}, {standort.get('country', 'Schweiz')}\n"
        f"Ortszeit: {wetter['time']}\n"
        f"Temperatur: {wetter['temperature_2m']} °C\n"
        f"Gefühlte Temperatur: {wetter['apparent_temperature']} °C\n"
        f"Luftfeuchtigkeit: {wetter['relative_humidity_2m']} %\n"
        f"Wetterlage: {beschreibung}\n"
        f"Niederschlag: {wetter['precipitation']} mm\n"
        f"Regen: {wetter['rain']} mm\n"
        f"Windgeschwindigkeit: {wetter['wind_speed_10m']} km/h"
    )


def hole_wettertext(ort=None, land=None):
    """Kompakter Aufruf fuer Raven: gibt die aktuellen Wetterdaten als Text zurueck."""
    standort = standort_suchen(ort, land)
    wetter = wetter_abrufen(standort["latitude"], standort["longitude"])
    return wetterdaten_erstellen(standort, wetter)


def qwen_antworten(wettertext):
    import ollama
    antwort = ollama.chat(
        model=MODELL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Du bist der freundliche Wetterassistent von PiControl 01. "
                    "Antworte immer auf Deutsch, kurz in hoechstens drei Saetzen. "
                    "Nenne den Standort und die aktuelle Temperatur. "
                    "Verwende ausschliesslich die uebergebenen Wetterdaten."
                ),
            },
            {
                "role": "user",
                "content": "Wie ist das aktuelle Wetter bei mir?\n\n" + wettertext,
            },
        ],
    )
    return antwort.message.content


def main():
    print("\n     PICONTROL 01 - WETTER\n")
    try:
        wettertext = hole_wettertext()
        print("Wetterdaten erfolgreich abgerufen:\n")
        print(wettertext)
        print("\nQwen erstellt deine Antwort ...\n")
        print(qwen_antworten(wettertext))
    except Exception as fehler:
        print(f"Fehler: {fehler}")


if __name__ == "__main__":
    main()