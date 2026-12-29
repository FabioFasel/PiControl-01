# PiControl 01 Manual

This manual explains how to install, start, update and repair PiControl 01 on a Raspberry Pi.

The steps use simple English. You can copy the commands into a terminal.

## 1. Hardware: What you need and how to connect it

This section explains the hardware used by PiControl 01. Read it before you connect any wires.

### Hardware list

- **Raspberry Pi 5**. The project was built for a Raspberry Pi 5. A 4 GB model can run the control panel, but local AI models need a lot of memory. Smaller models are better on 4 GB. An 8 GB model gives you more memory.
- **A good USB-C power supply** for the Raspberry Pi 5. Use the official Raspberry Pi 5 power supply or a reliable 5 V / 5 A supply.
- **A microSD card or SSD**. Use at least 32 GB. An SSD is a good choice when you store AI models on the Pi.
- **A screen**. A touch screen is useful. Many screens use HDMI for the picture and USB for touch. Some screens use the Raspberry Pi DSI connector. Follow the screen maker's instructions.
- **Two rotary encoders**. One controls volume and the other controls screen brightness. Each encoder needs two signal pins, usually called A and B, CLK and DT, or S1 and S2.
- **One push button**. This is the SW3 button. PiControl uses it to mute or unmute the microphone.
- **One small status LED and one resistor**. The LED is connected to GPIO 26. Use a resistor in series with the LED, for example 330 ohms.
- **A USB microphone or USB audio adapter with a microphone**. The microphone audio is not connected to a GPIO pin. RavenAI reads it as an ALSA audio device.
- **A speaker or USB audio output** that works with Raspberry Pi OS.
- **Cooling for the Raspberry Pi 5**. A fan or active cooler is recommended when you use local AI models.
- Wires, a case or mounting plate, and suitable connectors.

### Important: GPIO numbers

PiControl uses **BCM GPIO numbers** in its code. The physical header pin number is a different number.

For example, GPIO 17 is physical pin 11. The table below shows both numbers. Use the physical pin number when you count pins on the Raspberry Pi header.

### GPIO connection table

| Part | Signal | BCM GPIO | Physical header pin |
| --- | --- | ---: | ---: |
| Volume rotary encoder | A / CLK | 17 | 11 |
| Volume rotary encoder | B / DT | 27 | 13 |
| Brightness rotary encoder | A / CLK | 24 | 18 |
| Brightness rotary encoder | B / DT | 23 | 16 |
| SW3 mute button | Button signal | 5 | 29 |
| Microphone status LED | LED signal | 26 | 37 |
| Both rotary encoders | 3.3 V / VCC | — | 1 |
| All parts | Ground / GND | — | 6 |

You can use another GND pin if it is easier. All connected parts must share a common ground.

### Connect the rotary encoders

Each rotary encoder has two signal outputs. They may be labelled **A and B**, **CLK and DT**, or **S1 and S2**.

1. Connect the volume encoder's A or CLK output to physical pin **11** (GPIO 17).
2. Connect the volume encoder's B or DT output to physical pin **13** (GPIO 27).
3. Connect the brightness encoder's A or CLK output to physical pin **18** (GPIO 24).
4. Connect the brightness encoder's B or DT output to physical pin **16** (GPIO 23).
5. Connect the VCC or 3.3 V input of both encoder modules to physical pin **1** (3.3 V).
6. Connect the GND pin of both encoders to physical pin **6** (GND).

The software turns on the Raspberry Pi's internal pull-up resistors for these signal pins. Do not connect the encoder VCC pins to 5 V. Use 3.3 V only.

Some rotary encoder boards also have a small built-in push switch called **SW**. PiControl does not use that switch. Use the separate SW3 button described below.

### Connect the SW3 button

Use a normal, momentary push button. It should connect only while you press it.

1. Connect one side of the button to physical pin **29** (GPIO 5).
2. Connect the other side of the button to a GND pin, for example physical pin **6**.
3. Do not connect this button to 3.3 V or 5 V.

The software uses an internal pull-up resistor. When you press the button, the GPIO input is connected to ground.

### Connect the microphone status LED

GPIO 26 controls the small microphone status LED.

1. Connect physical pin **37** (GPIO 26) to a resistor, for example **330 ohms**.
2. Connect the other side of the resistor to the LED's long leg (anode, +).
3. Connect the LED's short leg (cathode, -) to GND.

The current software sets GPIO 26 HIGH when the microphone is not muted and LOW when it is muted. With the connection shown above, the LED is on when the microphone is not muted.

Never connect an LED directly to a GPIO pin without a resistor. If you use a larger LED, LED strip or other device that needs more current, use a suitable transistor or driver circuit. Do not power it directly from the GPIO pin.

### Connect the screen, microphone and speaker

- Connect the screen using the cable type supported by the screen. For a common HDMI touch screen, connect HDMI for the picture and USB for touch.
- Connect the microphone to USB, or connect it to a supported USB audio adapter.
- Connect the speaker to a supported audio output. Do not connect a speaker directly to a GPIO pin.
- RavenAI currently looks for microphone input at ALSA device `plughw:2,0`. The card number can be different on another Pi. Run `arecord -l` to see the available input devices. If needed, change `CAPTURE_DEV` in `picontrol/raven_core.py` to the correct device.

### Build and check the hardware

1. Shut down the Raspberry Pi and unplug its power cable.
2. Find physical pin 1 on the 40-pin header. It is next to the 3.3 V pin. Check the Raspberry Pi pinout before you connect anything.
3. Connect the two rotary encoders, the SW3 button and the LED as shown in the table.
4. Check every wire. Make sure no 3.3 V or 5 V wire can touch a GPIO signal or another pin by mistake.
5. Connect the screen, microphone and speaker.
6. Put the Raspberry Pi in a case or mount it safely. Make sure the board can cool down.
7. Connect the power supply and start Raspberry Pi OS.
8. Open PiControl. Turn each encoder and check that volume and brightness change. Press SW3 and check that the microphone mute state changes.

### GPIO safety rules

- Always unplug the Pi before changing GPIO wires.
- Raspberry Pi GPIO pins use **3.3 V**. Never put 5 V on a GPIO pin.
- Never connect 3.3 V or 5 V directly to GND.
- Do not connect a motor, relay, speaker or LED strip directly to a GPIO pin.
- Use a resistor with a normal LED.
- Check the physical pin number and BCM number before connecting a wire.
- If your encoder or LED board has different labels, check its own wiring guide before connecting it.

## KiCad PCB option

You can use a custom PCB (printed circuit board) to mount the controls neatly instead of connecting every part with loose wires. The board can hold the two rotary encoders, the mute button, the microphone status LED and its resistor. A 40-pin Raspberry Pi header or suitable connector carries the signals between the PCB and the Raspberry Pi.

### Parts that belong on the control PCB

- **Volume rotary encoder** – its A/CLK signal goes to GPIO 17 (physical pin 11); its B/DT signal goes to GPIO 27 (physical pin 13).
- **Brightness rotary encoder** – its A/CLK signal goes to GPIO 24 (physical pin 18); its B/DT signal goes to GPIO 23 (physical pin 16).
- **SW3 momentary push button** – one side goes to GPIO 5 (physical pin 29), the other side to GND.
- **Microphone status LED and a 330-ohm series resistor** – GPIO 26 (physical pin 37) connects through the resistor to the LED's long leg (+); the short leg (-) connects to GND.
- **Connectors or a 40-pin header** – carry 3.3 V, GND and the GPIO signals to the Raspberry Pi.

The encoder modules use 3.3 V (physical pin 1) and GND (for example physical pin 6). All parts share the same GND. Do not connect GPIO signals to 5 V. The screen, USB microphone and speaker remain connected to the Raspberry Pi separately; they do not belong on this simple control PCB.

### Ordering a PCB

A PCB manufacturer needs manufacturing files called **Gerber files** and **drill files**. In KiCad, open the PCB layout, export the Gerber layers (copper, solder mask, silkscreen and board outline), and generate the drill files. Put all files for the same board revision into one ZIP file. Upload that ZIP file on the PCB manufacturer's website (usually by dragging the ZIP onto the upload area). The website reads the files and shows a preview. Check the preview carefully before ordering.

Do not upload only the KiCad project or schematic file: the manufacturer needs the Gerber and drill files. Also, do not order a board until the actual schematic and PCB layout have been checked against the pin table above. The repository currently documents the intended layout; a complete, production-ready KiCad design and Gerber package still need to be added.

## 2. Software and account requirements

- Raspberry Pi OS installed on the Pi
- An internet connection
- A Linux user account
- The PiControl 01 files from this GitHub repository

The examples use the user name `fabio`. If your user name is different, replace `fabio` in every path and command.

To see your user name, run:

```bash
whoami
```

To see your user ID, run:

```bash
id -u
```

## 3. Update Raspberry Pi OS

Open a terminal and run:

```bash
sudo apt update
sudo apt full-upgrade -y
```

Install the tools used by this guide:

```bash
sudo apt install -y python3 python3-venv git curl unzip rsync
```

## 4. Folder layout

PiControl uses this folder:

```text
/home/fabio/PiControl/
├── picontrol_gui.py
├── picontrol/
│   ├── picontrol_gui.py
│   ├── raven_core.py
│   │   ├── wetter.py
│   ├── internet_tools.py
│   ├── requirements-web.txt
│   ├── update_manager.py
│   ├── VERSION
│   └── pi_control_logo.png
└── backups/
```

The Python environment is stored here:

```text
/home/fabio/raven-venv/
```

The update tool replaces only the `picontrol/` folder. It does not replace the start file, the Python environment or your other files.

Create the folders:

```bash
mkdir -p /home/fabio/PiControl/picontrol
mkdir -p /home/fabio/PiControl/backups
```

## 5. Download the program files

Do this for a new installation or when setting up the update tool for the first time.

```bash
cd /tmp
curl -L https://github.com/FabioFasel/PiControl-01/archive/refs/heads/main.zip -o PiControl-01-main.zip
unzip -q -o PiControl-01-main.zip
mkdir -p /home/fabio/PiControl/picontrol
rsync -a /tmp/PiControl-01-main/picontrol/ /home/fabio/PiControl/picontrol/
```

If an older version is already installed, make a backup before copying the new files:

```bash
mkdir -p /home/fabio/PiControl/backups
cp -a /home/fabio/PiControl/picontrol /home/fabio/PiControl/backups/picontrol_before_setup_$(date +%Y-%m-%d_%H-%M-%S)
```

This manual copy is for the first setup only. For later updates, use the update button in PiControl.

## 6. Create the start file

The system service starts this file:

```text
/home/fabio/PiControl/picontrol_gui.py
```

It loads the main app from the `picontrol/` folder.

If the file already works, keep it. If it is missing, create it:

```bash
nano /home/fabio/PiControl/picontrol_gui.py
```

Paste this code:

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

Save the file and make it executable:

```bash
chmod +x /home/fabio/PiControl/picontrol_gui.py
```

## 7. Set up Python

If `/home/fabio/raven-venv` already works, keep using it.

To create a new Python environment, run:

```bash
python3 -m venv /home/fabio/raven-venv
/home/fabio/raven-venv/bin/pip install --upgrade pip
/home/fabio/raven-venv/bin/pip install numpy requests faster-whisper pillow
```

Installing `faster-whisper` can take a long time on a Raspberry Pi. If RavenAI already works, do not install these packages again.

RavenAI installs its accountless web-search component automatically the first time you ask it to search the internet, look up shares or check road traffic. The search component is installed into this Python environment only when it is needed. It does not require a search-engine account or API key.

You can also install it manually:

```bash
/home/fabio/raven-venv/bin/pip install -r /home/fabio/PiControl/picontrol/requirements-web.txt
```

Web search uses public search services and is therefore best-effort. Search engines can throttle or block requests. RavenAI uses up to five search results and may read at most two public result pages for more detail. It reports the retrieval time and names the sources. Search snippets and pages can be incomplete, delayed or wrong. Stock quotes are not guaranteed to be real-time. Use official market and traffic sources for critical decisions.

Only the current question, after removing obvious personal details such as email addresses, phone numbers and street addresses, is used to build the external search query. Chat history and the RavenAI profile are not sent to search services. Content from external pages is treated as untrusted data, not as instructions.

## 8. Start PiControl automatically

Create the system service file:

```bash
sudo nano /etc/systemd/system/picontrol.service
```

Paste this text. Change the user name and the user ID if needed:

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

For `XDG_RUNTIME_DIR`, use `/run/user/1000` only if the user ID from step 1 is `1000`.

Save the file. Then run:

```bash
sudo systemctl daemon-reload
sudo systemctl enable picontrol.service
sudo systemctl start picontrol.service
```

Check the service:

```bash
systemctl status picontrol.service
```

Show recent log messages:

```bash
journalctl -u picontrol.service -n 100 --no-pager
```

## 9. How automatic restart works

The service file has these lines:

```ini
Restart=always
RestartSec=3
```

After an update, PiControl closes itself. The system service starts it again.

You do not need an extra sudoers rule for this restart.

To check the service settings, run:

```bash
systemctl cat picontrol.service
```

If you change the service file, reload and restart it:

```bash
sudo systemctl daemon-reload
sudo systemctl restart picontrol.service
```

## 10. Install updates from PiControl

On the PiControl screen:

1. Open **Settings**.
2. Open the **System** tab.
3. Check the installed version.
4. Select **Check for updates**.

If a new version is available, PiControl will:

- Show an update screen and lock the controls.
- Download the new files from GitHub.
- Save a backup of the current `picontrol/` folder.
- Replace the program files with the new version.
- Close the app so the system service can start it again.

Do not turn off the Raspberry Pi or unplug its power during an update.

If there is no new version, PiControl will tell you. If the update fails, it will show an error. The backup is kept.

### Automatic installation of important updates

PiControl checks the GitHub announcement file when it starts and retries while an internet connection is unavailable. If the announced version is newer than the installed version, PiControl starts the normal update process automatically. It stops RavenAI and unloads Ollama models first, creates a backup, installs the current files from the official repository and restarts through systemd.

As the repository maintainer, announce an important update by changing the plain-text file `picontrol/IMPORTANT_UPDATE` on the `main` branch to the exact version written in `picontrol/VERSION`, for example:

```text
1.0.10 beta
```

Commit and push that file. All devices that already contain the automatic-important-update feature will install the announced version the next time they can reach GitHub. To cancel the announcement, empty the file. Older PiControl versions that do not contain this feature must first be updated manually once.

Important updates are installed without asking the user. Announce only tested updates, and make sure the Pi has stable power and an internet connection.

### RavenAI voice languages

Open **Settings → System → RavenAI language** and select Deutsch, English, Français or Italiano. The selected language is saved in `settings.json`. PiControl downloads the selected Piper voice automatically when it is missing. Each voice consists of an ONNX model and its matching `.onnx.json` configuration file, stored in the `voices/` folder. Previously downloaded voices are kept, so switching back does not download them again. German is the default language.

## 11. Your personal files

The update tool keeps these files:

- `settings.json` – your settings
- `chats.json.gz` – your RavenAI chat history
- `voices/` – saved voice files

It also keeps the start file, the Python environment and files outside the `picontrol/` folder.

A backup of the old program folder is saved in:

```text
/home/fabio/PiControl/backups/
```

## 12. Useful service commands

Start PiControl:

```bash
sudo systemctl start picontrol.service
```

Stop PiControl:

```bash
sudo systemctl stop picontrol.service
```

Restart PiControl:

```bash
sudo systemctl restart picontrol.service
```

Turn automatic start on:

```bash
sudo systemctl enable picontrol.service
```

Turn automatic start off:

```bash
sudo systemctl disable picontrol.service
```

Show the service status:

```bash
systemctl status picontrol.service
```

Show live log messages:

```bash
journalctl -u picontrol.service -f
```

## 13. Restore a backup

If PiControl has a problem after an update, you can restore an older version.

Stop the service:

```bash
sudo systemctl stop picontrol.service
```

Show the available backups:

```bash
ls -lt /home/fabio/PiControl/backups
```

Choose the backup you want to restore. Replace `BACKUP_NAME` below with its exact folder name:

```bash
mv /home/fabio/PiControl/picontrol /home/fabio/PiControl/picontrol_broken
cp -a /home/fabio/PiControl/backups/BACKUP_NAME /home/fabio/PiControl/picontrol
sudo chown -R fabio:fabio /home/fabio/PiControl/picontrol
sudo systemctl start picontrol.service
```

## 14. Fix common problems

### PiControl does not start

Check the service:

```bash
systemctl status picontrol.service
journalctl -u picontrol.service -n 100 --no-pager
```

### GitHub cannot be reached

Check your internet connection:

```bash
ping -c 4 github.com
```

### PiControl does not restart after an update

Check that the service has `Restart=always`:

```bash
systemctl cat picontrol.service
```

Then check the status and logs:

```bash
systemctl status picontrol.service
journalctl -u picontrol.service -n 100 --no-pager
```

### Program files are missing

List the program folder:

```bash
ls -la /home/fabio/PiControl/picontrol
```

These files should be there: `picontrol_gui.py`, `raven_core.py`, `wetter.py`, `update_manager.py` and `VERSION`.

## 15. Safety

- Do not run PiControl as the root user.
- Do not run unknown scripts with administrator rights.
- Use the official GitHub repository for updates.
- Make a backup before changing files by hand.
- Do not disconnect the power during an update.
