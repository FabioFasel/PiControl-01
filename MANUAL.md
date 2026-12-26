# PiControl 01 – Installation, Setup \& Updates

This guide explains how to prepare a Raspberry Pi 5, install PiControl 01, start it, update it and recover from common problems.

It is written for beginners. Follow the steps in order and copy commands exactly.

> \\\*\\\*Project status and hardware note\\\*\\\*
>
> This guide is based on the supplied PiControl 01 project documentation, repository README and the additional setup details supplied by the project owner. The automatic GUI start is configured with the `picontrol.service` systemd service described below. The exact Piper installation method still depends on the executable expected by the installed version of `raven\\\_core.py`.
>
> The audio card number can vary. Do not assume that the microphone or speaker is always `plughw:2,0`.

## 1\. What you need

### Hardware

* Raspberry Pi 5 (the project documentation describes the 4 GB model)
* Raspberry Pi OS 64-bit
* microSD card or NVMe storage
* Suitable Raspberry Pi power supply and active cooling
* Touchscreen connected and working
* PiControl 01 PCB and its rotary encoders / button
* SPH0645 I2S microphone
* MAX98357A I2S amplifier and compatible speaker
* Network connection for initial setup, weather data and GitHub update checks
* Keyboard and mouse for initial setup (recommended)

### Before you begin

1. Assemble and inspect the hardware.
2. Make sure the Raspberry Pi boots into the Raspberry Pi OS desktop.
3. Connect it to the network.
4. Open a Terminal window.
5. Do not connect or disconnect GPIO wires while the Raspberry Pi is powered.

**GPIO warning:** The Raspberry Pi GPIO uses 3.3 V logic. Never apply 5 V to a GPIO pin. The MAX98357A speaker outputs `SPK+` and `SPK−` are bridge outputs; neither is a ground connection.

## 2\. Update Raspberry Pi OS

Open a Terminal and run:

```bash
sudo apt update
sudo apt full-upgrade -y
```

If the system asks you to confirm something, read the question before answering. When the update has finished, reboot:

```bash
sudo reboot
```

After the Raspberry Pi has restarted, open Terminal again.

## 3\. Install required system packages

Copy and run:

```bash
sudo apt install -y \\\\
  git \\\\
  rsync \\\\
  curl \\\\
  python3 \\\\
  python3-venv \\\\
  python3-pip \\\\
  python3-tk \\\\
  python3-pil \\\\
  python3-pil.imagetk \\\\
  python3-rpi.gpio \\\\
  alsa-utils \\\\
  brightnessctl \\\\
  network-manager \\\\
  iw \\\\
  sox
```

What these packages are for:

|Package|Purpose|
|-|-|
|`git`|Downloads and updates the project repository|
|`rsync`|Copies application files safely|
|`curl`|Downloads installation files|
|`python3`, `python3-venv`, `python3-pip`|Python and its virtual environments|
|`python3-tk`|Graphical interface|
|`python3-pil`, `python3-pil.imagetk`|Image and logo handling|
|`python3-rpi.gpio`|GPIO control|
|`alsa-utils`|Audio tools such as `arecord`, `aplay` and `amixer`|
|`brightnessctl`|Display brightness control|
|`network-manager`, `iw`|Wi-Fi management and fallback scanning|
|`sox`|Audio test and conversion utility|

If `apt` reports that a package cannot be found, do not randomly substitute another package. Copy the complete error message and investigate the package name for your Raspberry Pi OS version.

## 4\. Download the PiControl 01 repository

The project repository is:

`https://github.com/FabioFasel/PiControl-01`

Download it into your home directory:

```bash
cd \\\~
git clone https://github.com/FabioFasel/PiControl-01.git
```

If the repository has already been cloned, do not run `git clone` again. Go into the existing folder instead:

```bash
cd \\\~/picontrol-01
```

Check that the application folder exists:

```bash
ls
ls picontrol
```

According to the project documentation, the application files are in the repository's `picontrol/` folder. Expected files include:

* `picontrol\\\_gui.py`
* `raven\\\_core.py`
* `wetter.py`
* `pi\\\_control\\\_logo.png`

If the `picontrol/` folder or these files are missing, stop here. The repository layout may have changed and the remaining commands need to be adjusted.

## 5\. Create the application folder

The documented installation location is `/opt/picontrol`.

Create it and give your current user permission to manage its files:

```bash
sudo install -d -o "$USER" -g "$USER" /opt/picontrol
```

Copy the application files from the repository:

```bash
rsync -av \\\~/picontrol-01/picontrol/ /opt/picontrol/
```

Check the result:

```bash
ls -la /opt/picontrol
```

You should see the application files, including `picontrol\\\_gui.py` and `raven\\\_core.py`.

> \\\*\\\*Why not use `--delete` during the first installation?\\\*\\\*
>
> A simple copy is safer for beginners. The update section later explains how to synchronize new application files while protecting local data.

## 6\. Create a Python virtual environment

A virtual environment keeps the Python packages for PiControl 01 separate from other Python software on the Raspberry Pi.

The following command creates a virtual environment that can also see the Raspberry Pi OS Python packages installed with `apt` (for example Tkinter and RPi.GPIO):

```bash
mkdir -p \\\~/PiControl
python3 -m venv --system-site-packages \\\~/PiControl/venv
```

Activate it:

```bash
source \\\~/PiControl/venv/bin/activate
```

When it is active, the terminal prompt normally begins with `(venv)`.

Update pip:

```bash
python -m pip install --upgrade pip
```

Install the Python packages listed in the project documentation:

```bash
python -m pip install numpy requests faster-whisper ollama
```

Check that Python can import them:

```bash
python -c "import numpy, requests, faster\\\_whisper, ollama; print('Python packages OK')"
```

If installation fails, keep the full error message. `faster-whisper` and its dependencies can require additional build or system libraries depending on the Raspberry Pi OS release and available Python wheels. Do not continue as if the installation succeeded.

To leave the virtual environment:

```bash
deactivate
```

To activate it again later:

```bash
source \\\~/PiControl/venv/bin/activate
```

## 7\. Install and prepare Ollama

RavenAI uses Ollama to run local language models.

Install Ollama using its official installation script:

```bash
curl -fsSL https://ollama.com/install.sh | sh
```

Check whether the Ollama service is running:

```bash
systemctl status ollama
```

If the status screen opens, press `q` to leave it.

If the service is not running, try:

```bash
sudo systemctl enable --now ollama
```

Download the models named in the supplied project documentation:

```bash
ollama pull qwen2.5:1.5b
ollama pull gemma2:2b
ollama pull qwen3.5:2b
```

**Model-name check:** These are the model identifiers recorded in the supplied PiControl 01 documentation. Before changing them, compare them with the model names actually used in `raven\\\_core.py`. If Ollama says a model does not exist, do not silently choose a different model; check the code and the current Ollama model catalogue.

List the installed models:

```bash
ollama list
```

Test a model:

```bash
ollama run qwen2.5:1.5b
```

Type a short question. To leave the interactive chat, press `Ctrl+D`.

The Raspberry Pi 5 has limited memory compared with a desktop computer. Downloading and running several models uses storage and RAM. The project documentation says RavenAI checks available memory and can fall back to Flash mode.

## 8\. Install and prepare Piper text-to-speech

PiControl 01 uses Piper for spoken responses. The supplied project documentation expects:

* A Piper executable available to `raven\\\_core.py`
* German voice model `de\\\_DE-thorsten-medium.onnx`
* The voice model inside `/opt/picontrol/voices/`

Create the voice folder:

```bash
mkdir -p /opt/picontrol/voices
```

Check it:

```bash
ls -lh /opt/picontrol/voices/
```

Place the following files in that folder:

```text
/opt/picontrol/voices/de\\\_DE-thorsten-medium.onnx
/opt/picontrol/voices/de\\\_DE-thorsten-medium.onnx.json
```

The `.json` file is the matching voice configuration, if supplied with the voice model.

**Piper installation is not fully specified in the supplied project files.** The correct executable package and installation source depend on the Piper version selected by the project. Do not download a random binary. Before proceeding, confirm the expected Piper executable path in `raven\\\_core.py` and use the matching Piper release and voice files.

If Piper is already installed, check whether the executable can be found:

```bash
command -v piper
```

If that command prints a path, Piper is on the system `PATH`. If it prints nothing, the executable may be stored in the virtual environment or another project-specific location. Check the path expected by `raven\\\_core.py`.

## 9\. Check the GPIO and hardware configuration

The project code uses **BCM GPIO numbering**, not the physical pin numbers printed in a 40-pin header diagram.

The supplied project documentation lists this mapping:

|PiControl 01 function|BCM GPIO|
|-|-:|
|Volume encoder A|GPIO 17|
|Volume encoder B|GPIO 27|
|Brightness encoder A|GPIO 24|
|Brightness encoder B|GPIO 23|
|Microphone mute button SW3|GPIO 5|
|Microphone/status LED|GPIO 26|

The code uses pull-up inputs for the rotary encoders and button. The LED is an output; the documentation describes `LOW` as muted and `HIGH` as active.

Before starting the GUI:

1. Check that the PCB wiring matches the current source code.
2. Check that the LED is connected to the intended GPIO.
3. Check that the encoders and button do not short a 3.3 V GPIO to 5 V.
4. Do not assume that a physical header pin number is the same as its BCM GPIO number.

The mapping above is taken from the supplied project documentation. If the PCB or Python code has changed, the actual code and final PCB pinout take priority.

## 10\. Check the display brightness tool

Check whether the display brightness device is visible:

```bash
brightnessctl
```

Show the maximum brightness value:

```bash
brightnessctl max
```

Show the current brightness value:

```bash
brightnessctl get
```

If `brightnessctl` reports that no device is available or permission is denied, the display brightness control may need device-specific configuration. Do not assume every touchscreen exposes brightness through the same Linux backlight interface.

## 11\. Check the audio devices

Audio is hardware- and device-tree-specific. The project documentation expects the Google Voice HAT ALSA card name `sndrpigooglevoi` and a `PCM` / `softvol` mixer, but the actual card number and available controls must be checked on each device.

List playback devices:

```bash
aplay -l
```

List capture devices:

```bash
arecord -l
```

List ALSA card names:

```bash
cat /proc/asound/cards
```

Check the expected mixer controls:

```bash
amixer -c sndrpigooglevoi scontrols
```

If the card name is not found, use the card name shown by `cat /proc/asound/cards` and inspect the audio configuration before changing it.

### Audio device number

The supplied code documentation currently describes microphone capture as:

```text
plughw:2,0
```

This is a device-specific setting, not a universal value. On another Raspberry Pi, the Google Voice HAT card may receive a different number. Confirm the correct card using `arecord -l` and `aplay -l` before changing application settings.

### Important audio warning

The previously reported very shrill and excessively loud speaker output was caused by a defective cable. If this symptom occurs, check the cable and its connections first; do not assume that the amplifier, ALSA volume or software configuration is necessarily at fault. Replace a defective cable before continuing audio tests.

Do not assume that the existence of the Google Voice HAT sound card proves that the microphone and amplifier are wired or configured correctly. A card can be detected while playback or recording is still faulty.

Before testing the speaker:

* Turn the amplifier volume/gain down where the hardware supports it.
* Use a low-level test signal.
* Stop immediately if the sound is unexpectedly loud, harsh or distorted.
* Never connect `SPK+` or `SPK−` to GND.

The final audio overlay and ALSA configuration should be documented only after they have been tested successfully with the exact PiControl 01 PCB, microphone and amplifier. Do not blindly enable both `googlevoicehat-soundcard` and `max98357a` overlays on the same I2S controller.

## 12\. Start PiControl 01 manually

Make sure the Raspberry Pi is logged into its graphical desktop. The GUI is a Tkinter application and needs a graphical display session.

Activate the virtual environment:

```bash
source \\\~/PiControl/venv/bin/activate
```

Start the GUI:

```bash
python /opt/picontrol/picontrol\\\_gui.py
```

If the GUI opens, the basic application launch is working.

To stop the application when it is running in the terminal, press:

```text
Ctrl+C
```

If you see an error, copy the complete traceback from the terminal. The last few lines are often especially useful, but the full message is better.

### Test RavenAI separately

The project documentation also describes starting the assistant separately:

```bash
source \\\~/PiControl/venv/bin/activate
python /opt/picontrol/raven\\\_core.py
```

Use this only as a diagnostic test. The GUI and assistant may normally be started or managed by the GUI itself; check the current code before running two copies at the same time.

## 13\. Start PiControl 01 automatically with systemd

After the GUI starts correctly when launched manually, configure the automatic start with a systemd service. This makes PiControl 01 start automatically when the Raspberry Pi enters the graphical desktop target.

### 13.1 Check the Linux user name

The example below uses the user `fabio`. Replace **every occurrence** of `fabio` with the actual Linux user name on your Raspberry Pi.

Display your current user name with:

```bash
whoami
```

The example also uses user ID `1000` in `XDG\\\_RUNTIME\\\_DIR`. Check your user ID with:

```bash
id -u
```

If the result is not `1000`, replace `1000` in the service file with the number shown by this command.

### 13.2 Create the service file

Open the service file with:

```bash
sudo nano /etc/systemd/system/picontrol.service
```

Paste the following content. Replace `fabio` with your own user name in `User`, `WorkingDirectory`, `XAUTHORITY` and `ExecStart`. Also adjust the Python environment path if yours is different. This example expects the virtual environment at `/home/fabio/raven-venv` and the application at `/home/fabio/PiControl`.

```ini
\\\[Unit]
Description=PiControl GUI Service
After=network-online.target lightdm.service sound.target
Wants=network-online.target

\\\[Service]
Type=simple
User=fabio
WorkingDirectory=/home/fabio/PiControl
Environment=DISPLAY=:0
Environment=XAUTHORITY=/home/fabio/.Xauthority
Environment=XDG\\\_RUNTIME\\\_DIR=/run/user/1000
Environment=LG\\\_WD=/tmp
ExecStart=/home/fabio/raven-venv/bin/python /home/fabio/PiControl/picontrol\\\_gui.py
Restart=always
RestartSec=3

\\\[Install]
WantedBy=graphical.target
```

Save the file in nano with **Ctrl+O**, confirm with **Enter**, and close nano with **Ctrl+X**.

> \\\*\\\*Important:\\\*\\\* The paths in `WorkingDirectory` and `ExecStart` must point to the folder and Python environment that actually contain your PiControl installation. They are not automatically the same as `/opt/picontrol` or `\\\~/PiControl/venv` mentioned in earlier setup examples. If you installed the program in another location, change these paths to match your installation.

### 13.3 Enable and start the service

Tell systemd to read the new service file:

```bash
sudo systemctl daemon-reload
```

Enable automatic startup:

```bash
sudo systemctl enable picontrol.service
```

To start PiControl immediately without rebooting:

```bash
sudo systemctl start picontrol.service
```

You can also enable and start it in one command:

```bash
sudo systemctl enable --now picontrol.service
```

Check whether the service is running:

```bash
systemctl status picontrol.service
```

After a reboot, PiControl 01 should start automatically. If the GUI does not appear, inspect the service log:

```bash
journalctl -u picontrol.service -b --no-pager
```

To stop or disable automatic startup:

```bash
sudo systemctl stop picontrol.service
sudo systemctl disable picontrol.service
```

## 14\. Update PiControl 01

This section updates the application files from the GitHub `main` branch while keeping local settings and user data.

### 14.1 Stop PiControl 01

If the GUI is running in a terminal, press `Ctrl+C`.

If it is running in another terminal, close it cleanly before updating. Do not copy new Python files over a running application.

### 14.2 Go to the repository

```bash
cd \\\~/picontrol-01
```

Check the current branch and local changes:

```bash
git status
git branch --show-current
```

If you have edited files inside the repository, do not discard those changes. Back them up or commit them before continuing.

### 14.3 Download the latest changes

```bash
git pull --ff-only
```

If Git reports a merge conflict or says that local changes would be overwritten, stop and read the message. Do not use `git reset --hard` as a quick fix.

### 14.4 Back up local application data

The project documentation identifies `settings.json` and `chats.json.gz` as local data. Back them up before copying updated files:

```bash
mkdir -p \\\~/PiControl/backups
```

If the files exist, copy them:

```bash
\\\[ ! -f /opt/picontrol/settings.json ] || cp -a /opt/picontrol/settings.json \\\~/PiControl/backups/
\\\[ ! -f /opt/picontrol/chats.json.gz ] || cp -a /opt/picontrol/chats.json.gz \\\~/PiControl/backups/
```

Also keep a backup of any local voice files or other files that are not tracked by Git.

### 14.5 Copy the updated application files

Run:

```bash
rsync -av \\\~/picontrol-01/picontrol/ /opt/picontrol/
```

This copies the latest repository files without deleting unrelated local files in `/opt/picontrol/`.

If the project later adopts a tested deployment process, this command can be replaced with a more controlled synchronization command. For now, preserving local files is safer than using `--delete`.

### 14.6 Update Python packages if required

Activate the virtual environment:

```bash
source \\\~/PiControl/venv/bin/activate
```

If the project has a `requirements.txt` file, install its declared dependencies:

```bash
if \\\[ -f \\\~/picontrol-01/requirements.txt ]; then
  python -m pip install -r \\\~/picontrol-01/requirements.txt
else
  echo "No requirements.txt found. Check the project documentation before changing Python packages."
fi
```

If no requirements file exists, do not guess that every update requires reinstalling all packages.

### 14.7 Start the updated application

```bash
python /opt/picontrol/picontrol\\\_gui.py
```

Check that the GUI opens and that the main functions still work.

## 15\. Check the installed version

The supplied project documentation says the version is defined near the top of:

```text
picontrol/picontrol\\\_gui.py
```

The documented format is:

```python
VERSION = "1.0.0"
```

To inspect the version line in the installed file:

```bash
grep -n 'VERSION' /opt/picontrol/picontrol\\\_gui.py
```

The repository documentation describes an automated GitHub release workflow that creates a release when the version changes on `main`. Confirm the current workflow file in the repository before relying on this behavior.

## 16\. Common problems

### `python: command not found`

Try:

```bash
python3 --version
```

Activate the project virtual environment:

```bash
source \\\~/PiControl/venv/bin/activate
```

Then use `python`.

### `No module named ...`

Activate the virtual environment and install the missing package if it is part of the documented project dependencies:

```bash
source \\\~/PiControl/venv/bin/activate
python -m pip install numpy requests faster-whisper ollama
```

For Tkinter, Pillow or RPi.GPIO, check the corresponding `apt` packages from section 3. The virtual environment was created with `--system-site-packages` so it can see those system packages.

### `No such file or directory: /opt/picontrol/picontrol\\\_gui.py`

Check the repository layout:

```bash
ls -la \\\~/picontrol-01
ls -la \\\~/picontrol-01/picontrol
ls -la /opt/picontrol
```

The supplied documentation expects the application files inside the repository's `picontrol/` directory.

### Ollama is not responding

Check the service:

```bash
systemctl status ollama
```

Start it if necessary:

```bash
sudo systemctl start ollama
```

List installed models:

```bash
ollama list
```

### The microphone or speaker is not detected

Run:

```bash
aplay -l
arecord -l
cat /proc/asound/cards
```

Do not change overlays or GPIO wiring until the actual card names, module labels and current configuration have been checked.

### The speaker is extremely loud, shrill or distorted

In the reported PiControl 01 setup, this symptom was caused by a defective cable. Stop playback, inspect the cable and connectors, and replace the defective cable before testing again. Do not continue playing loud test signals through a cable that may be damaged. If the problem remains with a known-good cable, then check the ALSA device, sample format, sample rate, channel count, overlay and physical wiring.

### The GUI cannot control display brightness

Run:

```bash
brightnessctl
brightnessctl max
brightnessctl get
```

The display must expose a backlight device supported by `brightnessctl`, and the logged-in user must have permission to control it.

## 17\. Useful commands – quick reference

|Task|Command|
|-|-|
|Update package list|`sudo apt update`|
|Upgrade Raspberry Pi OS|`sudo apt full-upgrade -y`|
|Enter repository|`cd \\\~/picontrol-01`|
|Update repository|`git pull --ff-only`|
|Activate Python environment|`source \\\~/PiControl/venv/bin/activate`|
|Leave Python environment|`deactivate`|
|Start PiControl GUI manually|`python /opt/picontrol/picontrol\\\_gui.py` (adjust path to your installation)|
|Enable automatic GUI start|`sudo systemctl enable picontrol.service`|
|Start GUI service now|`sudo systemctl start picontrol.service`|
|Check GUI service|`systemctl status picontrol.service`|
|List Ollama models|`ollama list`|
|Check playback devices|`aplay -l`|
|Check recording devices|`arecord -l`|
|Check ALSA cards|`cat /proc/asound/cards`|
|Check brightness|`brightnessctl get`|
|Reboot Raspberry Pi|`sudo reboot`|
|Shut down Raspberry Pi|`sudo poweroff`|

\---

## 18\. Before calling the installation complete

Use this checklist:

* \[ ] Raspberry Pi OS 64-bit is installed and updated.
* \[ ] The Raspberry Pi boots into its graphical desktop.
* \[ ] Required system packages are installed.
* \[ ] The GitHub repository has been cloned.
* \[ ] Application files are present in `/opt/picontrol/`.
* \[ ] The Python virtual environment has been created.
* \[ ] Python dependencies install and import successfully.
* \[ ] Ollama is running.
* \[ ] The model names used by the current application are installed.
* \[ ] Piper executable and matching German voice files are installed at the paths expected by the code.
* \[ ] The GPIO wiring matches the current source code.
* \[ ] The display brightness interface works.
* \[ ] The microphone is detected and records clean audio.
* \[ ] The amplifier plays a clean, low-level test signal.
* \[ ] The GUI starts without errors.
* \[ ] The `picontrol.service` file is configured with the correct user, application path and Python environment.
* \[ ] `picontrol.service` is enabled and the GUI starts automatically after reboot.
* \[ ] Local settings and chat history are preserved during an update.

**Do not mark the audio section complete until both recording and playback have been tested successfully on the actual hardware.**

