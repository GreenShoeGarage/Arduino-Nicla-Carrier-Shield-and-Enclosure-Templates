# Edit and reproduce the Rev C checks

Open any native project under `hardware/` in KiCad. Opening or importing a project does not require the generators. Each project carries its own symbol table, footprint table, footprints and STEP models. Carrier names identify the module. The two shield projects share the same edge and underside socket registration.

Run the following from the root of a working copy. The generators replace files under the corresponding output directories. The KiCad scripts use KiCad 9, its matching Python `pcbnew` binding and the standard footprint and project-template paths used on Linux. In the original build these were in `/usr/share/kicad/`. Use a separate Python environment for CadQuery 2.7, NumPy, Shapely 2, Gerbonara, Matplotlib, trimesh and ReportLab.

| Operation | Command |
| --- | --- |
| Generate pin CSVs | `python tools/contacts.py` |
| Rebuild electrical projects and board BOMs | `/usr/bin/python3 tools/build_boards.py` |
| Reopen, verify, render and package KiCad projects | `python tools/package_pcbs.py` |
| Audit native pads, netlist endpoints, socket orientation and workspace | `/usr/bin/python3 tools/inspect_boards.py` |
| Compare source-sheet transcription to pin CSVs | `python tools/review_source_map.py` |
| Rebuild CAM connectivity, overlay and drill comparison | `python tools/check_cam.py` |
| Extract the printed-part sections used in the fit drawings | `python tools/make_enclosure_sections.py` |
| Regenerate fit sheets and pin cards | `python tools/make_drawings.py` |
| Re-extract component envelopes from the bundled Arduino STEP files | `python tools/inspect_arduino_step.py` |
| Regenerate base and bezel STL and STEP | `python mechanical/enclosure.py` |
| Combine any carrier and shield into an editable STEP assembly | `python mechanical/assemble_stack.py Sense-Env Blank Env-blank.step` |
| Compare fresh PCB STEP exports with all six published board models | `python tools/compare_board_steps.py` |
| Compare the eight assembled stacks and access volumes | `python tools/check_stack.py mechanical/boards` |
| Check nut insertion, screw fit and terminal-to-bezel distances | `python tools/check_frame_hardware.py` |
| Check jumper and top solder-pad approach at every position | `python tools/check_pin_access.py` |

To regenerate a populated board STEP after a layout edit, run the command below for that project. Keep the native board coordinate origin and include unspecified footprints so carrier sockets and mechanical module models remain in the solid export. Verify the resulting component names and board registration before comparing fit. The parametric assembly accepts Sense-ME, Vision, Voice or Sense-Env and Prototype or Blank.

```sh
kicad-cli pcb export step --force --user-origin 0x0mm \
  -o mechanical/boards/Carrier-Vision.step \
  hardware/Carrier-Vision/Carrier-Vision.kicad_pcb
```

The measured clearances use nominal supplier parts, a 1.6 mm substrate and the fixed module mounting height in the assembly guide. Changing the connector series, module elevation or board thickness requires a new STEP and fit review.

Run `python tools/module_dock.py` to rebuild the female sockets and male header models. Run `python tools/check_module_dock.py` after the board STEP exports to verify keying, registration and module removal. Run `python mechanical/pin_setting_gauge.py` to rebuild its printable depth gauge.
