<div align="center">
  <h1>PiControl 01</h1>
  <p><b>A local smart desktop control unit with a custom PCB, touchscreen, GUI, physical rotary encoders, and an offline AI voice assistant running on Raspberry Pi 5.</b></p>

<p>
    <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge\&logo=python\&logoColor=white" alt="Python">
    <img src="https://img.shields.io/badge/Raspberry\_Pi-A22846?style=for-the-badge\&logo=raspberrypi\&logoColor=white" alt="Raspberry Pi">
    <img src="https://img.shields.io/badge/Tkinter-3776AB?style=for-the-badge\&logo=python\&logoColor=white" alt="Tkinter">
    <img src="https://img.shields.io/badge/Ollama-000000?style=for-the-badge\&logo=ollama\&logoColor=white" alt="Ollama">
    <img src="https://img.shields.io/badge/Linux-FCC624?style=for-the-badge\&logo=linux\&logoColor=black" alt="Linux">
  </p>
</div>

\---

## About the Project

**PiControl 01** is a custom smart desktop control unit built with a self-designed PCB, a custom 3D-printed case, a touchscreen display and rotary encoders. At its core runs a **Raspberry Pi 5** driving a custom Python GUI alongside **RavenAI**, a local voice and chat assistant that processes speech recognition, language models, and text-to-speech directly on the device without relying on the cloud.

\---

## Key Features

### Touchscreen GUI \& Hardware Controls

* **Multi-Page Interface:** Navigate between **Clock**, **Sliders \& Mic**, **RavenAI Chat**, **Settings**, and **Shutdown** with animated transitions and a top taskbar.
* **Rotary Encoders \& Button:**

  * Adjust volume (`GPIO 17` / `GPIO 27`) and screen brightness (`GPIO 24` / `GPIO 23`) from any screen with live on-screen feedback.
  * Mute or unmute the microphone (`GPIO 5` / `GPIO 26`) with hardware LED status feedback and zero interference with audio volume.
* **Clock, Stopwatch, Timer \& Alarms:**

  * Full-screen clock view plus stopwatch with lap/split times, countdown timer with quick presets and taskbar countdown pill, and up to three configurable alarms with snooze and audio alerts.
* **Standby \& Screensavers:** Automatic idle timeout with selectable **Sleeping Eyes** or **Fullscreen Clock** screensavers, waking on touch, voice activity, alarms, or rotary/button input.
* **Settings \& Wi-Fi Management:** Configure user name and weather location, toggle spoken responses and standby behavior, scan and connect to Wi-Fi networks via `nmcli` (with `iw` fallback), and check for newer releases on GitHub.

### RavenAI Local Voice \& Chat Assistant

* **Offline Speech Pipeline:** Captures audio via ALSA (`arecord`), transcribes speech locally using **faster-whisper**, and speaks responses aloud sentence by sentence via **Piper** (`aplay`).
* **Wake Word \& Voice Commands:** Listens for *"Raven"* / *"Hey Raven"*, answers general and weather questions (`wetter.py`), and executes voice commands for timers, alarms, and the stopwatch.
* **Multiple Local LLM Modes:** Switch between **Flash**, **Advanced**, and **Pro** models served by **Ollama**, including automatic RAM checks to fall back safely to a lighter model when available memory is low.
* **On-Screen Keyboard \& Chat History:** Type questions directly with the built-in virtual keyboard, browse or delete recent compressed chat sessions (`chats.json.gz`), and cancel active responses anytime.

\---

## Languages \& Tools Used

* **Language:** Python 3
* **GUI \& Graphics:** Tkinter, Pillow (`PIL`), `RPi.GPIO`
* **Speech-to-Text (STT):** faster-whisper
* **Local LLM Runtime:** Ollama
* **Text-to-Speech (TTS) \& Audio:** Piper, ALSA (`arecord`, `aplay`, `amixer`), `brightnessctl`
* **Network \& Weather:** NetworkManager (`nmcli`), Open-Meteo API

\---

## Installation, Setup \& Updates

New to Raspberry Pi or setting up PiControl 01 for the first time?

Follow the step-by-step guide in [**MANUAL.md**](MANUAL.md). It covers:

* Preparing Raspberry Pi OS and installing system packages
* Cloning the repository and installing the application files
* Creating the Python virtual environment
* Installing and preparing Ollama and the language models
* Preparing the Piper voice files
* Checking the display, GPIO and audio devices
* Starting PiControl 01
* Updating the application while preserving local settings and chat data
* Basic troubleshooting and safe recovery steps

**Important:** PiControl 01 uses specific hardware and audio settings. Complete the hardware and audio checks in the installation guide before relying on voice input or speaker output. Do not assume that the ALSA card number is always `2` on every installation.

