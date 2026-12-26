# PiControl 01 Manual

This manual explains how to install, start, update and repair PiControl 01 on a Raspberry Pi.

The steps use simple English. You can copy the commands into a terminal.

## 1. What you need

- A Raspberry Pi with Raspberry Pi OS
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

## 2. Update Raspberry Pi OS

Open a terminal and run:

```bash
sudo apt update
sudo apt full-upgrade -y
```

Install the tools used by this guide:

```bash
sudo apt install -y python3 python3-venv git curl unzip rsync
```

## 3. Folder layout

PiControl uses this folder:

```text
/home/fabio/PiControl/
├── picontrol_gui.py
├── picontrol/
│   ├── picontrol_gui.py
│   ├── raven_core.py
│   ├── wetter.py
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

## 4. Download the program files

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

## 5. Create the start file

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

## 6. Set up Python

If `/home/fabio/raven-venv` already works, keep using it.

To create a new Python environment, run:

```bash
python3 -m venv /home/fabio/raven-venv
/home/fabio/raven-venv/bin/pip install --upgrade pip
/home/fabio/raven-venv/bin/pip install numpy requests faster-whisper pillow
```

Installing `faster-whisper` can take a long time on a Raspberry Pi. If RavenAI already works, do not install these packages again.

## 7. Start PiControl automatically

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

## 8. How automatic restart works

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

## 9. Install updates from PiControl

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

## 10. Your personal files

The update tool keeps these files:

- `settings.json` – your settings
- `chats.json.gz` – your RavenAI chat history
- `voices/` – saved voice files

It also keeps the start file, the Python environment and files outside the `picontrol/` folder.

A backup of the old program folder is saved in:

```text
/home/fabio/PiControl/backups/
```

## 11. Change the version number

The version number is stored in:

```text
picontrol/VERSION
```

To edit it, run this command from the project folder:

```bash
nano picontrol/VERSION
```

Use a number such as:

```text
1.0.6
```

When you publish a new release, increase this number and upload it with the program files to the `main` branch on GitHub.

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
