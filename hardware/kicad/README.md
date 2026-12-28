# PiControl 01 – KiCad PCB files

This folder is for the circuit design and the files needed to make a printed circuit board (PCB) for PiControl 01.

A PCB makes the controls neater and easier to mount. Instead of many loose wires, the parts are placed on one board and connected with copper tracks.

## What goes on the board?

The control PCB is intended to hold:

- Two rotary encoders: one for volume and one for screen brightness.
- One small push button (SW3) to mute or unmute the microphone.
- One status LED and one 330-ohm resistor.
- A 40-pin Raspberry Pi header or suitable connector for the power, ground and signal wires.

The connections must match the PiControl software:

| Part | PCB signal | Raspberry Pi connection |
| --- | --- | --- |
| Volume encoder | A / CLK | GPIO 17, physical pin 11 |
| Volume encoder | B / DT | GPIO 27, physical pin 13 |
| Brightness encoder | A / CLK | GPIO 24, physical pin 18 |
| Brightness encoder | B / DT | GPIO 23, physical pin 16 |
| SW3 button | Button signal | GPIO 5, physical pin 29 |
| Status LED | LED through 330-ohm resistor | GPIO 26, physical pin 37 |
| Both encoders | 3.3 V | Physical pin 1 |
| All parts | GND | For example, physical pin 6 |

All parts share GND. Use 3.3 V only for the encoders. Never connect 5 V to a Raspberry Pi GPIO pin. The display, USB microphone and speaker connect to the Raspberry Pi separately; they are not part of this control PCB.

## How to order the PCB

You do not send the KiCad project file to the PCB factory. You send a ZIP file containing the **Gerber files** and the **drill files**.

1. Open the finished PCB layout in KiCad.
2. Export the Gerber layers: copper, solder mask, silkscreen and board outline (Edge.Cuts).
3. Generate the drill files in KiCad.
4. Put all Gerber and drill files for this board revision into one folder.
5. Compress that folder into a ZIP file.
6. Open the website of a PCB manufacturer and choose its PCB ordering service.
7. Drag the ZIP file onto the upload area (or use the upload button).
8. Wait for the website to create a preview. Check the board outline, holes and layer preview carefully.
9. Choose the board options, such as quantity, thickness and colour, then place the order.

Keep the ZIP file you used for the order. It records exactly which board version was manufactured. If the manufacturer offers assembly, it may also ask for a parts list (BOM) and placement file; these are not needed for a basic bare-PCB order.

## Files in this folder

The intended project structure is:

```text
hardware/kicad/
├── README.md
├── PiControl-01.kicad_pro
├── PiControl-01.kicad_sch
├── PiControl-01.kicad_pcb
└── fabrication/
    └── rev-a/
        ├── gerbers/
        ├── drill/
        └── PiControl-01-rev-a.zip
```

The KiCad files above are examples of the files that belong here. The repository currently contains these instructions, but it does not yet contain a complete, production-ready KiCad design or Gerber ZIP. Only order a PCB after the real design files have been added and checked against the pin connections above.
