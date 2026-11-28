# Compact S1 shields

These two 28.20 × 31.50 mm shields fit the 78.6 × 66.6 mm compact S1 frame for Nicla Sense ME, Vision, Voice and Sense Env. Both boards plug into H1 and H2 beside the Nicla. You can keep the compact base and bezel installed.

| Prototyping shield | Blank workspace shield |
| --- | --- |
| ![Top of the prototyping shield with two labeled pad rows and an isolated grid](docs/previews/S1-Shield-Prototype-top.jpg) | ![Top of the blank shield with a clear central workspace](docs/previews/S1-Shield-Blank-top.jpg) |
| 11 columns × 8 rows of individually isolated plated holes on 2.54 mm pitch. The specified drill diameter is 0.90 mm. Wire the desired grid holes to the A or B pad row. | A 27.20 × 20.00 mm rectangle stays clear on both faces for custom footprints and routing. The top-view KiCad coordinates run from (34.40, 45.00) to (61.60, 65.00) mm. |
| [KiCad / Flux project ZIP](downloads/S1-Shield-Prototype/S1-Shield-Prototype-KiCad-Flux.zip) · [Gerbers and drills ZIP](downloads/S1-Shield-Prototype/S1-Shield-Prototype-OSH-Park.zip) | [KiCad / Flux project ZIP](downloads/S1-Shield-Blank/S1-Shield-Blank-KiCad-Flux.zip) · [Gerbers and drills ZIP](downloads/S1-Shield-Blank/S1-Shield-Blank-OSH-Park.zip) |
| [Native PCB and schematic](hardware/S1-Shield-Prototype/) · [Schematic PDF](docs/drawings/S1-Shield-Prototype-schematic.pdf) · [BOM](hardware/S1-Shield-Prototype/BOM.csv) · [Populated STEP](mechanical/S1-Shield-Prototype.step) | [Native PCB and schematic](hardware/S1-Shield-Blank/) · [Schematic PDF](docs/drawings/S1-Shield-Blank-schematic.pdf) · [BOM](hardware/S1-Shield-Blank/BOM.csv) · [Populated STEP](mechanical/S1-Shield-Blank.step) |

## Assembly

1. Fit the 8-position Samtec SSW-108-01-G-S at X1 and the 9-position SSW-109-01-G-S at X2 on the **underside**. The socket openings face the carrier. [Prototype underside](docs/previews/S1-Shield-Prototype-bottom.jpg) · [Blank underside](docs/previews/S1-Shield-Blank-bottom.jpg)
2. With power disconnected, seat X1 on H1 and X2 on H2. Check pin 1 at each square pad. Every position from A1–A8 and B1–B9 has its own routed top pad. For example, carrier H2.6 (ground) mates with X2.6 and reaches P2.6.
3. Use the pin map for the installed module when wiring the shield. Some positions are NC. Check continuity at the top pads before applying power. Allow clearance for your components and trim projecting leads above the carrier. [Pin maps and enclosure files by model](../docs/Board-downloads.md)

## Verification

Both archived projects passed KiCad 9 ERC, DRC and schematic-to-PCB parity with zero unrouted pads. Copper and drill checks on the fabrication ZIPs recovered all 17 separate channels. On the prototyping shield, they also recovered 88 isolated grid holes. The pin audit compares the location and number of every underside socket contact with the matching male header on each of the four carrier PCBs. [Carrier-to-shield pin audit](verification/Carrier-to-shield.csv) · [Prototype reports](verification/S1-Shield-Prototype/) · [Blank reports](verification/S1-Shield-Blank/)

The fit check uses the populated shield STEP files and the existing compact assembly for each model, including the bezel, mounting screws and Nicla. It checks the seated parts and 20 mm of upward module travel. Physical fit and powered operation await a first article. [CAD fit results](verification/Compact-stack-fit.json)
