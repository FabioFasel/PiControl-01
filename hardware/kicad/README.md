# PiControl 01 hardware and KiCad files

PiControl 01 uses a custom PCB. Keep the editable hardware design files in this folder so they stay with the software source code.

## Recommended folder layout

```text
hardware/
└── kicad/
    ├── README.md
    ├── PiControl-01.kicad_pro
    ├── PiControl-01.kicad_sch
    ├── PiControl-01.kicad_pcb
    ├── symbols/
    ├── footprints/
    ├── 3dmodels/
    └── fabrication/
        └── rev-a/
            ├── gerbers/
            ├── drill/
            ├── BOM.csv
            └── pick-and-place/
```

The names above are examples. Use the actual project name and board revision in your files.

## What to store here

Commit the editable KiCad source files:
- `.kicad_pro` – project settings.
- `.kicad_sch` – circuit schematic.
- `.kicad_pcb` – PCB layout.
- Project-specific symbols and footprints that are not available in standard KiCad libraries.
- 3D models that are required to view the custom board.

For each board revision, keep the manufacturing outputs together:
- Gerber copper, solder mask, silkscreen and board outline files.
- Drill files.
- Bill of Materials (BOM).
- Pick-and-place / position files, if the board is assembled by a manufacturer.
- A short note with the revision and manufacturing date.

## Good practices

- Keep the KiCad schematic and PCB source files in Git. They are the source of truth.
- Use clear names such as `PiControl-01.kicad_pcb`.
- Use a separate folder for each hardware revision, for example `rev-a` and `rev-b`.
- Do not overwrite old manufacturing files after ordering a board. Keep the exact files used for each order.
- Add a short note when you change connectors, GPIO pins, power circuits or other hardware.
- Check that custom footprints and 3D models are included, or clearly document where they come from and their licence.
- Do not commit temporary lock files such as `*.lck`, auto-saves, caches or build folders.
- If a 3D model or other file becomes very large, consider Git LFS. Do not add generated files that can be recreated and are not needed.

## Current status

This folder contains the recommended structure and instructions. Add the real KiCad project, schematic and PCB files when they are ready.
