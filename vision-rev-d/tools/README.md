# Reproducing the Vision revision

For ordinary edits, open the supplied projects in KiCad 9. The native boards already contain the checked routing. The source generators below use the family files two directories above, including the original Vision carrier, its placement grid and its module STEP. Run a regeneration from a disposable checkout since it rewrites the outputs.

From the repository root, use the Python interpreter containing KiCad 9's matching pcbnew binding for build.py, board_routes.py, records.py, plots_data.py and extract.py. Use the interpreter with CadQuery 2.7 for models.py, gauge.py, assembly.py, access.py and render_assembly.py. Remaining checks and drawings use NumPy, SciPy, Pillow, Matplotlib and ReportLab. The visualizations use Open Sans. The STEP image renderer also uses a C++ compiler.

1. Run tools/build.py from this directory's parent using the KiCad interpreter, then run tools/board_routes.py with `apply verification/carrier-paths.json` from that same directory. Apply the reviewed routes once to the newly generated board. The paths file contains the exact final trace segments, copper layers and vias. Run tools/records.py and tools/models.py.
2. Run tools/export.py to create each project ZIP, reopen it with KiCad CLI, check ERC/DRC/parity, export its schematic PDF, and generate its Gerber and Excellon ZIP. Run tools/extract.py, tools/cam.py, tools/plots_data.py, tools/fabrication_dims.py and tools/mask_openings.py to compare those outputs.
3. Export both populated board STEP files with KiCad CLI, using each project directory to resolve its local models. Keep the common origin at 0 × 0 mm. Then run tools/assembly.py, tools/access.py, tools/gauge.py and tools/mesh_check.py. The assembly and access scripts use the shared base and shield STEP files.
4. Run tools/drawings.py, tools/figures.py and tools/render_assembly.py to generate the printable sheet and README images. Run the root tools/check_release.py on the packaged family ZIP to check the manifests and all nested project/production files.

Example for the board STEP, run from the vision-rev-d directory after installing the model files:

```sh
kicad-cli pcb export step --force --user-origin 0x0mm -o mechanical/boards/Vision-Carrier-D.step hardware/Vision-Carrier-D/Vision-Carrier-D.kicad_pcb
kicad-cli pcb export step --force --user-origin 0x0mm -o mechanical/boards/Vision-Cartridge-D.step hardware/Vision-Cartridge-D/Vision-Cartridge-D.kicad_pcb
```
