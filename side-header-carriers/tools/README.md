# Build the side-header carriers

The KiCad projects in each model's hardware folder can be edited directly. To regenerate the boards and verification evidence, use a working copy of the complete family repository. The per-model enclosure geometry can also be regenerated in each standalone kit. Run the commands below from the repository or kit root. Replace `voice` with `sense-me` or `sense-env` as needed.

## Enclosure only

Use Python with CadQuery and Open CASCADE. The shared frame generator and the model-specific vents, gates and engravings are dimensioned in millimetres. Run the mesh checker with NumPy. The section check also uses Pillow.

```sh
python side-header-carriers/tools/enclosures.py voice
python side-header-carriers/tools/meshes.py voice
python side-header-carriers/tools/vents.py voice
```

## PCB and fit evidence

Use KiCad 9 and its matching pcbnew Python module for design and pad-coordinate extraction. Other scripts use Python with NumPy, Pillow, ReportLab and CadQuery as applicable. The STEP and plot operations below require the KiCad command-line executable. The thumbnail renderer uses a C++ compiler and Open Sans.

1. Run `design.py MODEL` with the pcbnew interpreter. It crops the carrier to the two module banks and places its eight breakout connectors. The model-specific socket key, pin attributes and actual module STEP are included in the design.
2. Run `export.py MODEL` to export the native project ZIP, reopen its contents, perform ERC and parity DRC and plot the fabrication layers, drills and schematic PDF.
3. Run `extract.py MODEL` with the pcbnew interpreter, then `audit.py MODEL`, `artwork.py MODEL` and `drawing.py MODEL`. These cross-check the manufacturer pin order, header orientation, Gerber connectivity and both existing shield PCBs.
4. Export the populated carrier STEP from the KiCad board using the absolute user origin at 0 × 0 mm. Render its two sides as needed. Example for the Voice carrier follows.

```sh
board=side-header-carriers/voice/hardware/Voice-Side-Headers/Voice-Side-Headers.kicad_pcb
out=side-header-carriers/voice
kicad-cli pcb export step --force --user-origin 0x0mm -o "$out/mechanical/Voice-Side-Headers.step" "$board"
kicad-cli pcb render --side top --width 1100 --height 780 --zoom 0.78 --rotate 332,0,338 --quality basic --background opaque -o "$out/docs/Populated-top.png" "$board"
kicad-cli pcb render --side bottom --width 1100 --height 780 --zoom 0.78 --rotate 332,0,338 --quality basic --background opaque -o "$out/docs/Populated-bottom.png" "$board"
```

5. Run `enclosures.py MODEL`, `dock.py MODEL`, `fit.py MODEL`, `meshes.py MODEL` , `preview.py MODEL` and `stack_preview.py MODEL`. The fit check reopens separately exported solids for the three configurations and saves the compact assembly. Read the reports in the model's verification directory.
6. Run the family checker against the packaged release with `python tools/check_release.py path/to/release.zip`.
