# Arduino Nicla Voice side-header carrier

[![Nicla Voice seated in its female carrier sockets](docs/Populated-top.png)](docs/Populated-top.png)

This two-layer, 66.6 × 58.0 mm carrier fits the **Arduino Nicla Voice (ABX00061)**. It brings all eight J1 and nine J2 module positions to their own labeled 2.54 mm jumper, side-entry screw terminal and shield contact. The module plugs into keyed female sockets on the carrier. USB, ESLOV and battery connections stay on the module. The external PDM microphone plugs into native J6.

[Editable KiCad project ZIP for Flux](downloads/Voice-Side-Headers/Voice-Side-Headers-KiCad-Flux.zip) · [OSH Park Gerbers and drills](downloads/Voice-Side-Headers/Voice-Side-Headers-OSH-Park.zip) · [Schematic PDF](docs/Voice-Side-Headers-schematic.pdf) · [Parts list](hardware/Voice-Side-Headers/BOM.csv) · [Fit drawing and pin card, actual size](docs/Fit-and-pin-card.pdf)

## Follow a physical pin

| Module side | Carrier socket | Bench bank | Signals in native pin order |
| --- | --- | --- | --- |
| J1.1–J1.8 | W1 inner | A1–A8 | LPIO0, NC, CS, COPI, CIPO, SCLK, ADC2, ADC1 |
| J2.1–J2.9 | W2 inner | B1–B9 | SDA, SCL, LPIO1-TX, LPIO2-RX, LPIO3, GND, VDDIO, NC, VIN |

For example, native J2.6 (ground) seats in W2.6. Copper links this socket to jumper J2.6, terminal TB2.6 and male shield contact H2.6. On either shield, underside female X2.6 mates to H2.6 and reaches top pad P2.6. The square pad identifies position 1. In the carrier top view B1 is at the right-hand end of the terminal bank. Native NC positions have individual copper routes for physical continuity and must remain undriven. Only shield banks A and B have electrical mating contacts. [Pin-by-pin map with voltage and direction](docs/Side-header-pin-map.csv) · [Continuity checklist](verification/17-checked-contacts.csv)

| Component side | Solder side, looking at the underside |
| --- | --- |
| [![Top copper, solder mask and silkscreen](docs/Layout-top.png)](docs/Layout-top.png) | [![Bottom copper, solder mask and silkscreen](docs/Layout-bottom.png)](docs/Layout-bottom.png) |

## Choose the enclosure

[![The Nicla Voice lifts with J1 and J2. W1 and W2 remain soldered to the carrier.](docs/Module-socket-stack.png)](docs/Module-socket-stack.png)

[![Compact and shield enclosures with their removable bezels lifted](docs/Printable-enclosures.png)](docs/Printable-enclosures.png)

An 8 mm side inlet aligns with the onboard microphone. A 1.55 mm high passage admits sound even on a flat bench. The open bezel has extra clearance for the external PDM microphone flex. Both frames have an open top, an open centre under the module and outward-facing wire entries. Choose one base and its matching bezel.

| Installed hardware | Assembled frame, mm | Printable pair | Editable solids |
| --- | --- | --- | --- |
| Carrier and Nicla, with or without a [compact S1 shield](../../compact-shields/README.md) | 78.6 × 66.6 × 21.2 | [Base STL](mechanical/Voice-Compact-Base.stl) · [Bezel STL](mechanical/Voice-Compact-Bezel.stl) | [Base STEP](mechanical/Voice-Compact-Base.step) · [Bezel STEP](mechanical/Voice-Compact-Bezel.step) |
| Carrier, Nicla and either full-width family shield | 117.3 × 66.6 × 21.2 | [Base STL](mechanical/Voice-Shield-Base.stl) · [Bezel STL](mechanical/Voice-Shield-Bezel.stl) | [Base STEP](mechanical/Voice-Shield-Base.step) · [Bezel STEP](mechanical/Voice-Shield-Bezel.step) |

The shield base supports the unused far-side socket bodies with two insulating rests. Support the shield by hand when pressing parts into its grid. [Editable enclosure source](../tools/enclosures.py) · [Assembled compact stack STEP](mechanical/Voice-Compact-stack.step) · [Populated carrier STEP](mechanical/Voice-Side-Headers.step)

[![Section through the printed rail and its verified intake paths](docs/Enclosure-vent-detail.png)](docs/Enclosure-vent-detail.png)

The cross-section comes from the compact base STL. The same paths cleared the exported shield base at 0.55, 0.75 and 1.15 mm above a flat bench. [Measured STL sections](verification/Vent-sections.json)

## Assemble and power up

1. Print the two selected parts flat as supplied at 100% in mm. The starting profile for a Bambu Lab H2S is a 0.4 mm nozzle, unfilled PETG, 0.20 mm layers, four walls, 20% gyroid and supports off. Inspect the short bridges above the slots and ensure the nut pockets accept the selected nuts. The assembly takes four M3 × 10 mm socket-head screws for the PCB, four M3 × 8 mm socket-head screws for the bezel and eight M3 hex nuts. [Enclosure hardware and order numbers](../Enclosure-hardware.csv)
2. Fit W1/W2 opening upward. Leave outer W1 cavities **1, 5 and 8** open for the guide pins. Block the other five W1 outer cavities and all nine W2 outer cavities with the listed polarizers. Install the upward male jumpers and shield headers. Orient both terminal banks with wire entry facing the board edges.
3. Fit the downward male headers to the Nicla. Keep only guide pins **1, 5 and 8** on the W1 side, with unmodified factory mating tips. Set all seventeen electrical tips to 4.50 ±0.10 mm using the separate gauge printed at 0.10 mm layers. Verify a minimum 1.1 mm guide lead and use a removable 2.30 mm collar spacer when soldering. Check pin 1 against the native Arduino pinout and the fit drawing from the same viewing side. Use only the two side headers for this carrier. [Pin-setting gauge STL](../../mechanical/Pin-setting-gauge.stl) · [Illustrated header preparation, steps 1–5](../../docs/Socket-Assembly.md#prepare-the-two-mating-halves)
4. With the module removed and all supplies disconnected, meter each W contact to its listed jumper, terminal and shield contact. Check adjacent channels and cross-rail isolation. With an empty shield installed, repeat from W to the top shield pads and check C/D/E are isolated from A/B. Gauge the keyed fit unpowered and seat both rows evenly.
5. Install the PCB above the four bosses. Fit the matching bezel. Check every screw head, wire entry and jumper using the actual driver, leads and cable plugs.
6. Start from the module’s USB connector as the sole supply. Confirm B6 is ground and measure B7 (VDDIO_EXT) before connecting digital test equipment. GPIO follows the configured 1.8–3.3 V I/O domain. Use 0–1.8 V for analog inputs. B9 (VIN) accepts 3.5–5.5 V as an alternative supply. B7 defaults to a module output. Disable its internal I/O regulator before using an external I/O reference. Leave A2 and B8 undriven.
7. Record the same source at a fixed distance in and out of the enclosure, with the frame resting on its intended surface. Check the flex bend, USB plug and radio performance with the final cables installed.

## Verification

The released KiCad ZIP was extracted, then the project was reopened for ERC, DRC and schematic-to-PCB parity. All three checks passed, with zero unconnected pads. Independent Gerber/drill analysis checked all 17 distinct pathways through both shield variants, including their underside numbering. The fabrication export has two copper layers, 110 plated drill hits including vias, and four non-plated mount holes. [ERC](verification/Voice-Side-Headers/ERC.rpt) · [DRC and parity](verification/Voice-Side-Headers/DRC-parity.rpt) · [CAM connectivity](verification/Voice-Side-Headers/CAM.json) · [Fabrication ZIP audit](verification/Voice-Side-Headers/OSH-ZIP.json)

The compact, blank-shield and prototyping-shield CAD assemblies passed interference and access checks. The tests include 17 screwdriver approaches, 17 wire entries, the jumper banks, reset, native cable envelopes and a 20 mm module lift. Each of the four STL files reopened at its intended dimensions as a watertight solid with consistent winding. Live Flux import, the OSH Park order preview, Bambu Studio slicing, physical fit and powered testing remain unverified. [Key and socket measurements](verification/Socket-mating.json) · [Stack clearances by configuration](verification/Stack-fit.json) · [STL inspection](verification/Print-meshes.json)

## Arduino references

[Pinout](https://docs.arduino.cc/resources/pinouts/ABX00061-full-pinout.pdf) · [Schematic](https://docs.arduino.cc/resources/schematics/ABX00061-schematics.pdf) · [Datasheet](https://docs.arduino.cc/resources/datasheets/ABX00061-datasheet.pdf) · [Mechanical CAD](https://docs.arduino.cc/resources/models/ABX00061-step.zip)
