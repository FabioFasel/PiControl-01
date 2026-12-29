# Contributing to PiControl 01

Please read and follow the [Code of Conduct](CODE_OF_CONDUCT.md). Everyone is welcome to contribute, and everyone must treat others with respect.

Everyone is welcome to help with PiControl 01. You do not need to be an expert. You can report bugs, suggest ideas, improve the documentation or write code.

The simple rule is: **help the project, respect other people, and do not submit harmful or destructive changes.**

## How you can help

- Report a bug.
- Suggest a useful feature.
- Improve the manual or README.
- Fix a small problem in the code.
- Test PiControl on a Raspberry Pi and share what happened.
- Improve the user interface.

## Before making a change

1. Look through the open issues first. Someone may already be working on the same idea.
2. For a large change, open an issue and explain what you want to do.
3. Keep each change focused. Small changes are easier to check.
4. Be respectful in issues, reviews and discussions.

## Development setup

PiControl is made for Raspberry Pi OS and a Raspberry Pi 5.

1. Read the [manual](MANUAL.md).
2. Set up a working PiControl installation.
3. Make a copy of the repository or create a fork on GitHub.
4. Create a new branch for your change.
5. Make your change on that branch.

You can check Python syntax with:

```bash
python3 -m py_compile picontrol/picontrol_gui.py picontrol/raven_core.py picontrol/wetter.py picontrol/update_manager.py
```

A successful syntax check does not prove that the app works on the Raspberry Pi. Test the actual screen, GPIO parts, audio and update process when your change affects them.

## Alpha and beta testing

The `main` branch is reserved for stable releases. Do not put an alpha or beta version number on `main`.

Test builds are published from the `beta` branch. For a new test build, create or update the work on `beta` and set `picontrol/VERSION` to a new pre-release version, for example `1.0.13 alpha` or `1.0.13 beta`. After the change is pushed to `beta`, GitHub Actions creates a pre-release. PiControl devices with **Alpha-/Beta-Versionen** enabled in Settings can then find and install it.

Devices use the stable channel by default and do not receive pre-release builds unless the test-version switch is enabled.

## Code and hardware rules

- Use clear names and simple code.
- Keep the app working on the supported Raspberry Pi setup.
- Do not change GPIO pin assignments unless the change is needed and clearly explained.
- Do not add large dependencies without a good reason.
- Do not remove user settings, chat history or voice files during an update.
- Do not make the updater replace files outside its intended project folder.
- Do not add secret data, passwords, Wi-Fi details, API keys or access tokens.

## What we do not accept

Please do not submit:

- Malware, spyware, hidden data collection or code that steals information.
- Code that damages the device, deletes user data or intentionally breaks updates.
- Unsafe GPIO wiring instructions or code that can damage hardware.
- Spam, copied work without permission, or changes that have nothing to do with the project.
- Personal attacks, harassment or disrespectful messages.

In other words: help out, but do not do anything harmful, dishonest or destructive.

## Tests

Before you open a pull request:

- Run the Python syntax check above.
- Test the changed feature when possible.
- Test on a Raspberry Pi if the change uses the screen, GPIO, sound, AI models or system services.
- Check that existing settings and user data are still safe.
- Update the manual if the way to install or use PiControl has changed.

Tell us honestly which tests you did and which tests you could not do.

## Pull requests

1. Push your branch to GitHub.
2. Open a pull request against the `main` branch.
3. Fill in the pull request template.
4. Explain what changed and why.
5. Add screenshots or logs when they help.
6. Reply to questions and make changes when needed.

A pull request is not accepted automatically. The project maintainer checks each change and decides whether it is safe and useful for PiControl.

Thank you for helping to improve PiControl 01!
