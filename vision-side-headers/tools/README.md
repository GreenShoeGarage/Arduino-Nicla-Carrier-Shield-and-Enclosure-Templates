# Reproduce the S1 carrier

Open the native project for ordinary editing. The scripts under this directory also reproduce the variant from the family’s J1/J2 design and check the production files. Run generation in a working copy of the complete family repository. KiCad 9.0.2 and its matching Python pcbnew module performed the native checks. CAD tooling uses CadQuery 2.7. Documentation tools use Pillow, SciPy, NumPy, ReportLab and Open Sans.

1. Run design.py with the KiCad Python interpreter. The output includes local symbols, footprints, component models, a compact outline, shell mounting datums, and a dedicated eight-connector schematic. It retains the family's verified A/B fanout.
2. Run export.py to package the KiCad project, unpack and check it, and create the Gerber/drill ZIP and schematic PDF. Open the native files under hardware/Vision-Side-Headers when editing by hand. Export the STEP model from that same project with an absolute origin of 0 × 0 mm. Run the standard KiCad 3D renderer with top and bottom views for the populated previews.
3. Run extract.py with pcbnew, followed by audit.py, artwork.py and drawing.py. The checks use the archived source, actual Gerbers and drills, independent J1/J2 pin order, and existing shield mating coordinates. artwork.py also creates solder-side and component-side illustrations.
4. Run frame.py and fit.py with CadQuery and meshes.py with NumPy. fit.py reads the board STEP and the existing shield STEP files, writes the compact assembly, and checks the three configurations.
5. For release, run tools/check_release.py from the repository root against the finished family ZIP. The check verifies each content hash and compares every packaged native project member to its editable counterpart.
