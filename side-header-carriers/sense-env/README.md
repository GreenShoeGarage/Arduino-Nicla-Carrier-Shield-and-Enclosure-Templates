# Arduino Nicla Sense Env side-header carrier

[![Nicla Sense Env seated in its female carrier sockets](docs/Populated-top.png)](docs/Populated-top.png)

This two-layer, 66.6 × 58.0 mm carrier fits the **Arduino Nicla Sense Env (ABX00089)**. It brings all eight J1 and nine J2 module positions to their own labeled 2.54 mm jumper, side-entry screw terminal and shield contact. The module plugs into keyed female sockets on the carrier. Use the native ESLOV and optional PMOD interfaces directly. Sense Env has no onboard USB connector.

[Editable KiCad project ZIP for Flux](downloads/Sense-Env-Side-Headers/Sense-Env-Side-Headers-KiCad-Flux.zip) · [OSH Park Gerbers and drills](downloads/Sense-Env-Side-Headers/Sense-Env-Side-Headers-OSH-Park.zip) · [Schematic PDF](docs/Sense-Env-Side-Headers-schematic.pdf) · [Parts list](hardware/Sense-Env-Side-Headers/BOM.csv) · [Fit drawing and pin card, actual size](docs/Fit-and-pin-card.pdf)

## Follow a physical pin

| Module side | Carrier socket | Bench bank | Signals in native pin order |
| --- | --- | --- | --- |
| J1.1–J1.8 | W1 inner | A1–A8 | P201, P012, P103, P101, P100, P102, P013, P014 |
| J2.1–J2.9 | W2 inner | B1–B9 | P101, P100, P109-TX, P110-RX, RST_EXT, GND, VCC3V3, NC, IN |

For example, native J2.6 (ground) seats in W2.6. Copper links this socket to jumper J2.6, terminal TB2.6 and male shield contact H2.6. On either shield, underside female X2.6 mates to H2.6 and reaches top pad P2.6. The square pad identifies position 1. In the carrier top view B1 is at the right-hand end of the terminal bank. Native NC positions have individual copper routes for physical continuity and must remain undriven. Only shield banks A and B have electrical mating contacts. [Pin-by-pin map with voltage and direction](docs/Side-header-pin-map.csv) · [Continuity checklist](verification/17-checked-contacts.csv)

| Component side | Solder side, looking at the underside |
| --- | --- |
| [![Top copper, solder mask and silkscreen](docs/Layout-top.png)](docs/Layout-top.png) | [![Bottom copper, solder mask and silkscreen](docs/Layout-bottom.png)](docs/Layout-bottom.png) |

## Choose the enclosure

[![The Nicla Sense Env lifts with J1 and J2. W1 and W2 remain soldered to the carrier.](docs/Module-socket-stack.png)](docs/Module-socket-stack.png)

[![Compact and shield enclosures with their removable bezels lifted](docs/Printable-enclosures.png)](docs/Printable-enclosures.png)

Three 2.7 mm intake slots and a relieved upper rim expose the environmental sensor area. A wider cable gate admits the native PMOD connection. Both frames have an open top, an open centre under the module and outward-facing wire entries. Choose one base and its matching bezel.

| Installed hardware | Assembled frame, mm | Printable pair | Editable solids |
| --- | --- | --- | --- |
| Carrier and Nicla, with or without a [compact S1 shield](../../compact-shields/README.md) | 78.6 × 66.6 × 21.2 | [Base STL](mechanical/Sense-Env-Compact-Base.stl) · [Bezel STL](mechanical/Sense-Env-Compact-Bezel.stl) | [Base STEP](mechanical/Sense-Env-Compact-Base.step) · [Bezel STEP](mechanical/Sense-Env-Compact-Bezel.step) |
| Carrier, Nicla and either full-width family shield | 117.3 × 66.6 × 21.2 | [Base STL](mechanical/Sense-Env-Shield-Base.stl) · [Bezel STL](mechanical/Sense-Env-Shield-Bezel.stl) | [Base STEP](mechanical/Sense-Env-Shield-Base.step) · [Bezel STEP](mechanical/Sense-Env-Shield-Bezel.step) |

The shield base supports the unused far-side socket bodies with two insulating rests. Support the shield by hand when pressing parts into its grid. [Editable enclosure source](../tools/enclosures.py) · [Assembled compact stack STEP](mechanical/Sense-Env-Compact-stack.step) · [Populated carrier STEP](mechanical/Sense-Env-Side-Headers.step)

[![Section through the printed rail and its verified intake paths](docs/Enclosure-vent-detail.png)](docs/Enclosure-vent-detail.png)

The cross-section comes from the compact base STL. The same paths cleared the exported shield base at 0.55, 0.75 and 1.15 mm above a flat bench. [Measured STL sections](verification/Vent-sections.json)

## Assemble and power up

1. Print the two selected parts flat as supplied at 100% in mm. The starting profile for a Bambu Lab H2S is a 0.4 mm nozzle, unfilled PETG, 0.20 mm layers, four walls, 20% gyroid and supports off. Inspect the short bridges above the slots and ensure the nut pockets accept the selected nuts. The assembly takes four M3 × 10 mm socket-head screws for the PCB, four M3 × 8 mm socket-head screws for the bezel and eight M3 hex nuts. [Enclosure hardware and order numbers](../Enclosure-hardware.csv)
2. Fit W1/W2 opening upward. Leave outer W1 cavities **1, 6 and 8** open for the guide pins. Block the other five W1 outer cavities and all nine W2 outer cavities with the listed polarizers. Install the upward male jumpers and shield headers. Orient both terminal banks with wire entry facing the board edges.
3. Fit the downward male headers to the Nicla. Keep only guide pins **1, 6 and 8** on the W1 side, with unmodified factory mating tips. Set all seventeen electrical tips to 4.50 ±0.10 mm using the separate gauge printed at 0.10 mm layers. Verify a minimum 1.1 mm guide lead and use a removable 2.30 mm collar spacer when soldering. Check pin 1 against the native Arduino pinout and the fit drawing from the same viewing side. Use only the two side headers for this carrier. [Pin-setting gauge STL](../../mechanical/Pin-setting-gauge.stl) · [Illustrated header preparation, steps 1–5](../../docs/Socket-Assembly.md#prepare-the-two-mating-halves)
4. With the module removed and all supplies disconnected, meter each W contact to its listed jumper, terminal and shield contact. Check adjacent channels and cross-rail isolation. With an empty shield installed, repeat from W to the top shield pads and check C/D/E are isolated from A/B. Gauge the keyed fit unpowered and seat both rows evenly.
5. Install the PCB above the four bosses. Fit the matching bezel. Check every screw head, wire entry and jumper using the actual driver, leads and cable plugs.
6. Use a single current-limited supply for initial bring-up. With the supply off, wire +5 V to B9 (IN) and the return to B6. Turn it on and confirm 3.3 V at B7 before attaching signals. B9 accepts 2.3–6.5 V. B7 is the regulated rail and can also serve as a single-source regulated 3.3 V bypass input. Leave B8 undriven. Check that the module has R5 fitted before using B5 as active-low external reset. The physical P101 contacts A4/B1 and P100 contacts A5/B2 become common on the module. Keep each pair separate during bare-carrier testing.
7. The Arduino STEP omits the header bores. Before soldering, dry-fit both strips to the physical module, check 2.54 mm pitch and 20.32 mm row spacing, and confirm pin 1 at the connector end. Check the actual PMOD accessory envelope and compare environmental readings in and out of the enclosure.

## Verification

The released KiCad ZIP was extracted, then the project was reopened for ERC, DRC and schematic-to-PCB parity. All three checks passed, with zero unconnected pads. Independent Gerber/drill analysis checked all 17 distinct pathways through both shield variants, including their underside numbering. The fabrication export has two copper layers, 110 plated drill hits including vias, and four non-plated mount holes. [ERC](verification/Sense-Env-Side-Headers/ERC.rpt) · [DRC and parity](verification/Sense-Env-Side-Headers/DRC-parity.rpt) · [CAM connectivity](verification/Sense-Env-Side-Headers/CAM.json) · [Fabrication ZIP audit](verification/Sense-Env-Side-Headers/OSH-ZIP.json)

The compact, blank-shield and prototyping-shield CAD assemblies passed interference and access checks. The tests include 17 screwdriver approaches, 17 wire entries, the jumper banks, reset, native cable envelopes and a 20 mm module lift. Each of the four STL files reopened at its intended dimensions as a watertight solid with consistent winding. Live Flux import, the OSH Park order preview, Bambu Studio slicing, physical fit and powered testing remain unverified. [Key and socket measurements](verification/Socket-mating.json) · [Stack clearances by configuration](verification/Stack-fit.json) · [STL inspection](verification/Print-meshes.json)

## Arduino references

[Pinout](https://docs.arduino.cc/resources/pinouts/ABX00089-full-pinout.pdf) · [Schematic](https://docs.arduino.cc/resources/schematics/ABX00089-schematics.pdf) · [Datasheet](https://docs.arduino.cc/resources/datasheets/ABX00089-datasheet.pdf) · [Mechanical CAD](https://docs.arduino.cc/resources/models/ABX00089-step.zip)
