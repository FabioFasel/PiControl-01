# PiControl 01

**Control More. Do More.**

PiControl 01 is a touch-friendly control panel for the Raspberry Pi.

It brings these tools together in one simple screen:

- Clock, stopwatch, timer and alarm
- Volume and screen brightness controls
- Wi-Fi settings
- RavenAI voice assistant with automatic voice downloads (German, English, French and Italian)
- Accountless web research for current information, shares and Swiss road traffic
- System settings and software updates

## Documentation

See the [PiControl 01 Manual](MANUAL.md) for setup, installation, updates and help.

## Software updates

Open **Settings → System** and select **Check for updates**.

PiControl checks the latest version on GitHub. If an update is available, it saves a backup and updates the program files. Your personal settings, RavenAI chats and downloaded voice files are kept.

The app closes after the update. The system service starts it again.

### Important updates

PiControl also checks the repository file [picontrol/IMPORTANT_UPDATE](picontrol/IMPORTANT_UPDATE) automatically at startup and while it is running. If the file contains a version newer than the installed one, PiControl installs the update automatically as soon as GitHub is reachable.

To announce a mandatory update, the maintainer writes the exact target version from `picontrol/VERSION` into `picontrol/IMPORTANT_UPDATE` (for example, `1.0.11`). Leave the file empty when no mandatory update is active. The normal version file must be updated and committed as well.

## Project files

```text
picontrol/
├── picontrol_gui.py
├── raven_core.py
├── wetter.py
├── internet_tools.py
├── requirements-web.txt
├── update_manager.py
├── VERSION
└── pi_control_logo.png
```

## Hardware design

PiControl 01 uses a custom PCB. The recommended place for KiCad schematics, PCB layouts, custom footprints and board manufacturing files is [hardware/kicad](hardware/kicad/README.md).

## Community

Please read the [Code of Conduct](CODE_OF_CONDUCT.md) and [Contributing Guide](CONTRIBUTING.md) before taking part in the project.

## Version

The current version is stored in `picontrol/VERSION`.

## Contributing

Everyone is welcome to help. Please read the [Contributing Guide](CONTRIBUTING.md) before making changes. GitHub also provides forms for bug reports and feature requests when you open a new issue.

## Security

Please read the [Security Policy](SECURITY.md) to see which versions are supported and how to report a security problem.
