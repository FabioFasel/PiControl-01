# PiControl 01

**Control More. Do More.**

PiControl 01 is a touch-friendly control panel for the Raspberry Pi.

It brings these tools together in one simple screen:

- Clock, stopwatch, timer and alarm
- Volume and screen brightness controls
- Wi-Fi settings
- RavenAI voice assistant
- System settings and software updates

## Documentation

See the [PiControl 01 Manual](MANUAL.md) for setup, installation, updates and help.

## Software updates

Open **Settings → System** and select **Check for updates**.

PiControl checks the latest version on GitHub. If an update is available, it saves a backup and updates the program files. Your personal settings, RavenAI chats and voice files are kept.

The app closes after the update. The system service starts it again.

## Project files

```text
picontrol/
├── picontrol_gui.py
├── raven_core.py
├── wetter.py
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
