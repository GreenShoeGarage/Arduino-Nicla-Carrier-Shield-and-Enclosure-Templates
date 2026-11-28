# Green Shoe Garage Arduino Nicla Bench System

Eight carrier options from Green Shoe Garage cover the Nicla Sense ME, Vision, Voice and Sense Env. Each carrier brings module contacts to labeled 2.54 mm male headers and side-entry screw terminals. The S1 boards break out all 17 side-header positions. The shields plug into the matching carrier through underside female sockets. On S1 carriers, shield banks A and B carry the module signals.

| Family | Base board | Prototyping shield | Blank workspace shield |
| --- | --- | --- | --- |
| Arduino Nicla Sense ME (ABX00050) | [S1 carrier](side-header-carriers/sense-me/README.md) breaks out the two side headers. The [Rev C carrier](hardware/Carrier-Sense-ME/) uses a separate harness for auxiliary contacts. [Enclosures and downloads](docs/Board-downloads.md#nicla-sense-me). | [Nicla Prototyping Shield](hardware/Shield-Prototype/) has a 27 × 8 grid of isolated holes. | [Nicla Blank Shield](hardware/Shield-Blank/) leaves 69.45 × 20.00 mm clear on both faces. |
| Arduino Nicla Vision (ABX00051) | [S1 carrier](vision-side-headers/README.md) breaks out the two side headers. The [Rev D carrier](vision-rev-d/README.md) uses a removable cartridge for 18 auxiliary contacts. [Enclosures and downloads](docs/Board-downloads.md#nicla-vision). | [Nicla Prototyping Shield](hardware/Shield-Prototype/) has a 27 × 8 grid of isolated holes. | [Nicla Blank Shield](hardware/Shield-Blank/) leaves 69.45 × 20.00 mm clear on both faces. |
| Arduino Nicla Voice (ABX00061) | [S1 carrier](side-header-carriers/voice/README.md) breaks out the two side headers. The [Rev C carrier](hardware/Carrier-Voice/) adds a harness for the Voice auxiliary contacts. [Enclosures and downloads](docs/Board-downloads.md#nicla-voice). | [Nicla Prototyping Shield](hardware/Shield-Prototype/) has a 27 × 8 grid of isolated holes. | [Nicla Blank Shield](hardware/Shield-Blank/) leaves 69.45 × 20.00 mm clear on both faces. |
| Arduino Nicla Sense Env (ABX00089) | [S1 carrier](side-header-carriers/sense-env/README.md) breaks out the two side headers. The [Rev C carrier](hardware/Carrier-Sense-Env/) adds a harness for auxiliary and PMOD contacts. [Enclosures and downloads](docs/Board-downloads.md#nicla-sense-env). | [Nicla Prototyping Shield](hardware/Shield-Prototype/) has a 27 × 8 grid of isolated holes. | [Nicla Blank Shield](hardware/Shield-Blank/) leaves 69.45 × 20.00 mm clear on both faces. |

For the **78.6 × 66.6 mm compact S1 frame**, choose the [compact prototyping shield (11 × 8 grid) or compact blank workspace shield (27.20 × 20.00 mm)](compact-shields/README.md). The larger family shields in the table above use the wider frame.

## Nicla Vision direct-stack revision D

[Assembly and wiring drawing (PDF)](vision-rev-d/docs/Vision-D-wiring-and-fit.pdf) · [Cartridge wiring BOM](vision-rev-d/docs/Module-side-cables-BOM.csv) · [Flux project ZIPs](docs/Board-downloads.md#nicla-vision)

![Nicla Vision seated and exploded. W1 and W2 remain on the carrier, J1 and J2 lift with the module, and the cartridge mates to AUX1.](vision-rev-d/docs/Module-socket-stack.png)

The carrier’s female W1 and W2 sockets receive the male pins on the underside of the Vision. W1 carries eight side-header positions and W2 carries nine. They feed shield banks A and B. Ten pickup leads and two JST pigtails bring 18 auxiliary contacts to the cartridge. Its third plug mates with the carrier’s AUX1 socket. From there, PCB traces reach the jumpers, screw terminals and shield pads. [Follow C3 (SWDIO) from the Vision to the terminal](vision-rev-d/docs/Vision-Carrier-D-C3.png).

## Open a board

Download or clone the repository and open the chosen board’s `.kicad_pro` in KiCad 9. Launch the Schematic Editor or PCB Editor from the project window. Copy the full board folder when moving a design so its project-relative library paths still resolve.

In Flux, select **Import → Project** and choose the KiCad ZIP for one board. For fabrication, the matching OSH Park ZIP contains its Gerbers and drills. The index also includes the schematic PDFs and orderable BOMs. [PCB downloads by model](docs/Board-downloads.md).

The board projects include local symbols, footprints and STEP models. The Vision Rev D carrier uses four copper layers. Its cartridge, the S1 and Rev C carriers, and all four shields use two. Live Flux import and OSH Park order previews remain unverified.

## View PCB files on GitHub

Gerber Viewer for GitHub displays an interactive KiCanvas preview on a KiCad PCB or schematic file page.

1. Enable the [Gerber Viewer for GitHub Chrome extension](https://chromewebstore.google.com/detail/gerber-viewer-for-github/kjempphffigplmkbpjamikbfgpmdfbfn).
2. Open this repository in that browser and follow a PCB or schematic link below.
3. Zoom into a connector and toggle the copper, silkscreen and outline layers to follow its signal path.

When creating a GitHub repository from the release ZIP, commit the extracted folders so each board and schematic has an individual file page.

| Board | PCB layout | Schematic |
| --- | --- | --- |
| Sense ME side-header carrier · S1 | [View PCB](side-header-carriers/sense-me/hardware/Sense-ME-Side-Headers/Sense-ME-Side-Headers.kicad_pcb) | [View schematic](side-header-carriers/sense-me/hardware/Sense-ME-Side-Headers/Sense-ME-Side-Headers.kicad_sch) |
| Sense ME carrier · Rev C | [View PCB](hardware/Carrier-Sense-ME/Carrier-Sense-ME.kicad_pcb) | [View schematic](hardware/Carrier-Sense-ME/Carrier-Sense-ME.kicad_sch) |
| Vision side-header carrier · S1 | [View PCB](vision-side-headers/hardware/Vision-Side-Headers/Vision-Side-Headers.kicad_pcb) | [View schematic](vision-side-headers/hardware/Vision-Side-Headers/Vision-Side-Headers.kicad_sch) |
| Vision carrier · Rev D | [View PCB](vision-rev-d/hardware/Vision-Carrier-D/Vision-Carrier-D.kicad_pcb) | [View schematic](vision-rev-d/hardware/Vision-Carrier-D/Vision-Carrier-D.kicad_sch) |
| Vision cartridge · Rev D | [View PCB](vision-rev-d/hardware/Vision-Cartridge-D/Vision-Cartridge-D.kicad_pcb) | [View schematic](vision-rev-d/hardware/Vision-Cartridge-D/Vision-Cartridge-D.kicad_sch) |
| Voice side-header carrier · S1 | [View PCB](side-header-carriers/voice/hardware/Voice-Side-Headers/Voice-Side-Headers.kicad_pcb) | [View schematic](side-header-carriers/voice/hardware/Voice-Side-Headers/Voice-Side-Headers.kicad_sch) |
| Voice carrier · Rev C | [View PCB](hardware/Carrier-Voice/Carrier-Voice.kicad_pcb) | [View schematic](hardware/Carrier-Voice/Carrier-Voice.kicad_sch) |
| Sense Env side-header carrier · S1 | [View PCB](side-header-carriers/sense-env/hardware/Sense-Env-Side-Headers/Sense-Env-Side-Headers.kicad_pcb) | [View schematic](side-header-carriers/sense-env/hardware/Sense-Env-Side-Headers/Sense-Env-Side-Headers.kicad_sch) |
| Sense Env carrier · Rev C | [View PCB](hardware/Carrier-Sense-Env/Carrier-Sense-Env.kicad_pcb) | [View schematic](hardware/Carrier-Sense-Env/Carrier-Sense-Env.kicad_sch) |
| Prototyping shield | [View PCB](hardware/Shield-Prototype/Shield-Prototype.kicad_pcb) | [View schematic](hardware/Shield-Prototype/Shield-Prototype.kicad_sch) |
| Blank workspace shield | [View PCB](hardware/Shield-Blank/Shield-Blank.kicad_pcb) | [View schematic](hardware/Shield-Blank/Shield-Blank.kicad_sch) |
| Compact S1 prototyping shield | [View PCB](compact-shields/hardware/S1-Shield-Prototype/S1-Shield-Prototype.kicad_pcb) | [View schematic](compact-shields/hardware/S1-Shield-Prototype/S1-Shield-Prototype.kicad_sch) |
| Compact S1 blank workspace shield | [View PCB](compact-shields/hardware/S1-Shield-Blank/S1-Shield-Blank.kicad_pcb) | [View schematic](compact-shields/hardware/S1-Shield-Blank/S1-Shield-Blank.kicad_sch) |

The extension also opens committed Gerber and Excellon files and PCB fabrication ZIPs. [Gerber and drill downloads](docs/Board-downloads.md).

## Routing verification

KiCad ERC, DRC and schematic-to-PCB parity passed for the released projects with zero unrouted pads. The S1 audits traced all 17 physical positions on each carrier through the exported copper and plated drills to its jumper, terminal and both shields’ numbered pads. Physical continuity, connector retention and powered operation still require bench checks.

| Family | Verification report | Continuity checklist | Complete verification package |
| --- | --- | --- | --- |
| Nicla Sense ME | [S1](side-header-carriers/sense-me/README.md#verification) · [Rev C](verification/README.md) | [S1 side headers](side-header-carriers/sense-me/verification/17-checked-contacts.csv) · [Rev C contacts](docs/pinmaps/sense-me.csv) | [S1 reports](side-header-carriers/sense-me/verification/) · [Rev C reports](verification/Carrier-Sense-ME/) |
| Nicla Vision | [S1](vision-side-headers/README.md#verification) · [Rev D](vision-rev-d/docs/Verification.md) | [S1 side headers](vision-side-headers/verification/17-checked-contacts.csv) · [Rev D contacts](vision-rev-d/verification/End-to-end.csv) | [S1 reports](vision-side-headers/verification/) · [Rev D reports](vision-rev-d/verification/) |
| Nicla Voice | [S1](side-header-carriers/voice/README.md#verification) · [Rev C](verification/README.md) | [S1 side headers](side-header-carriers/voice/verification/17-checked-contacts.csv) · [Rev C contacts](docs/pinmaps/voice.csv) | [S1 reports](side-header-carriers/voice/verification/) · [Rev C reports](verification/Carrier-Voice/) |
| Nicla Sense Env | [S1](side-header-carriers/sense-env/README.md#verification) · [Rev C](verification/README.md) | [S1 side headers](side-header-carriers/sense-env/verification/17-checked-contacts.csv) · [Rev C contacts](docs/pinmaps/sense-env.csv) | [S1 reports](side-header-carriers/sense-env/verification/) · [Rev C reports](verification/Carrier-Sense-Env/) |
| Shared shields | [Shield routing](verification/README.md) | [Bench pin cards (PDF)](docs/drawings/Bench-pin-cards.pdf) | [Prototyping shield](verification/Shield-Prototype/) · [Blank shield](verification/Shield-Blank/) |

The Vision Rev D report identifies the module pickup for each auxiliary signal and the reserved positions. The family compatibility notes record voltage domains, keying, keepouts and open fit questions, including the Sense Env header bores omitted from Arduino’s STEP. [Compatibility notes](docs/Compatibility.md) · [Earlier Vision Rev C design](Rev-C-reference.md).

## Board gallery

Select a 3D view or PCB layout to open the full-size image. The S1 renders show each Nicla seated in its carrier sockets. Component-side layouts are shown in the tables. Expand the solder-side layouts to inspect traces from underneath.

### Arduino Nicla side-header carriers

| Board | 3D view | PCB layout |
| --- | --- | --- |
| [Sense ME side-header carrier · S1](side-header-carriers/sense-me/hardware/Sense-ME-Side-Headers/) · [Exploded socket view](side-header-carriers/sense-me/docs/Module-socket-stack.png) | [![Sense ME seated in carrier sockets](side-header-carriers/sense-me/docs/Populated-top.png)](side-header-carriers/sense-me/docs/Populated-top.png) | [![Sense ME S1 component-side artwork](side-header-carriers/sense-me/docs/Layout-top.png)](side-header-carriers/sense-me/docs/Layout-top.png) |
| [Vision side-header carrier · S1](vision-side-headers/hardware/Vision-Side-Headers/) · [Exploded socket view](vision-side-headers/docs/Module-socket-stack.png) | [![Vision side-header carrier · S1 populated 3D view](vision-side-headers/docs/Populated-top.png)](vision-side-headers/docs/Populated-top.png) | [![Vision side-header carrier · S1 component-side PCB layout](vision-side-headers/docs/Layout-top.png)](vision-side-headers/docs/Layout-top.png) |
| [Voice side-header carrier · S1](side-header-carriers/voice/hardware/Voice-Side-Headers/) · [Exploded socket view](side-header-carriers/voice/docs/Module-socket-stack.png) | [![Voice seated in carrier sockets](side-header-carriers/voice/docs/Populated-top.png)](side-header-carriers/voice/docs/Populated-top.png) | [![Voice S1 component-side artwork](side-header-carriers/voice/docs/Layout-top.png)](side-header-carriers/voice/docs/Layout-top.png) |
| [Sense Env side-header carrier · S1](side-header-carriers/sense-env/hardware/Sense-Env-Side-Headers/) · [Exploded socket view](side-header-carriers/sense-env/docs/Module-socket-stack.png) | [![Sense Env seated in carrier sockets](side-header-carriers/sense-env/docs/Populated-top.png)](side-header-carriers/sense-env/docs/Populated-top.png) | [![Sense Env S1 component-side artwork](side-header-carriers/sense-env/docs/Layout-top.png)](side-header-carriers/sense-env/docs/Layout-top.png) |

<details>
<summary>Solder-side PCB layouts for the carriers, cartridge and shields</summary>

| Board | Underside layout |
| --- | --- |
| Sense ME S1 | [![Sense ME S1 solder-side layout](side-header-carriers/sense-me/docs/Layout-bottom.png)](side-header-carriers/sense-me/docs/Layout-bottom.png) |
| Vision S1 | [![Vision S1 solder-side layout](vision-side-headers/docs/Layout-bottom.png)](vision-side-headers/docs/Layout-bottom.png) |
| Voice S1 | [![Voice S1 solder-side layout](side-header-carriers/voice/docs/Layout-bottom.png)](side-header-carriers/voice/docs/Layout-bottom.png) |
| Sense Env S1 | [![Sense Env S1 solder-side layout](side-header-carriers/sense-env/docs/Layout-bottom.png)](side-header-carriers/sense-env/docs/Layout-bottom.png) |
| Sense ME Rev C | [![Sense ME Rev C solder-side layout](docs/previews/nicla-rev-c-carrier-sense-me-bottom-layout.png)](docs/previews/nicla-rev-c-carrier-sense-me-bottom-layout.png) |
| Vision Rev D | [![Vision Rev D solder-side layout](vision-rev-d/docs/Vision-Carrier-D-B-Cu-bottom.png)](vision-rev-d/docs/Vision-Carrier-D-B-Cu-bottom.png) |
| Voice Rev C | [![Voice Rev C solder-side layout](docs/previews/nicla-rev-c-carrier-voice-bottom-layout.png)](docs/previews/nicla-rev-c-carrier-voice-bottom-layout.png) |
| Sense Env Rev C | [![Sense Env Rev C solder-side layout](docs/previews/nicla-rev-c-carrier-sense-env-bottom-layout.png)](docs/previews/nicla-rev-c-carrier-sense-env-bottom-layout.png) |
| Vision Rev D cartridge | [![Vision Rev D cartridge solder-side layout](vision-rev-d/docs/Vision-Cartridge-D-B-Cu-bottom.png)](vision-rev-d/docs/Vision-Cartridge-D-B-Cu-bottom.png) |
| Prototyping shield | [![Prototyping shield solder-side layout](docs/previews/nicla-rev-c-shield-prototype-bottom-layout.png)](docs/previews/nicla-rev-c-shield-prototype-bottom-layout.png) |
| Blank shield | [![Blank shield solder-side layout](docs/previews/nicla-rev-c-shield-blank-bottom-layout.png)](docs/previews/nicla-rev-c-shield-blank-bottom-layout.png) |

</details>

### Arduino Nicla auxiliary carriers and shields

| Board | 3D view | PCB layout |
| --- | --- | --- |
| [Sense ME carrier · Rev C](hardware/Carrier-Sense-ME/) · [Exploded socket view](docs/previews/Sense-ME-Rev-C-socket-stack.png) | [![Sense ME carrier · Rev C populated 3D view](docs/previews/Carrier-Sense-ME-top.jpg)](docs/previews/Carrier-Sense-ME-top.jpg) | [![Sense ME carrier · Rev C component-side PCB layout](docs/previews/nicla-rev-c-carrier-sense-me-layout.png)](docs/previews/nicla-rev-c-carrier-sense-me-layout.png) |
| [Vision carrier · Rev D](vision-rev-d/hardware/Vision-Carrier-D/) · [Exploded socket view](vision-rev-d/docs/Module-socket-stack.png) | [![Vision carrier · Rev D assembled with the prototype shield](docs/previews/vision-rev-d-seated-stack.png)](docs/previews/vision-rev-d-seated-stack.png) | [![Vision carrier · Rev D component-side PCB layout](vision-rev-d/docs/Vision-Carrier-D-all.png)](vision-rev-d/docs/Vision-Carrier-D-all.png) |
| [Vision cartridge · Rev D](vision-rev-d/hardware/Vision-Cartridge-D/) | [![Vision cartridge · Rev D underside with the male AUX2 plug](docs/previews/vision-rev-d-cartridge-underside.png)](docs/previews/vision-rev-d-cartridge-underside.png) | [![Vision cartridge · Rev D component-side PCB layout](vision-rev-d/docs/Vision-Cartridge-D-all.png)](vision-rev-d/docs/Vision-Cartridge-D-all.png) |
| [Voice carrier · Rev C](hardware/Carrier-Voice/) · [Exploded socket view](docs/previews/Voice-Rev-C-socket-stack.png) | [![Voice carrier · Rev C populated 3D view](docs/previews/Carrier-Voice-top.jpg)](docs/previews/Carrier-Voice-top.jpg) | [![Voice carrier · Rev C component-side PCB layout](docs/previews/nicla-rev-c-carrier-voice-layout.png)](docs/previews/nicla-rev-c-carrier-voice-layout.png) |
| [Sense Env carrier · Rev C](hardware/Carrier-Sense-Env/) · [Exploded socket view](docs/previews/Sense-Env-Rev-C-socket-stack.png) | [![Sense Env carrier · Rev C populated 3D view](docs/previews/Carrier-Sense-Env-top.jpg)](docs/previews/Carrier-Sense-Env-top.jpg) | [![Sense Env carrier · Rev C component-side PCB layout](docs/previews/nicla-rev-c-carrier-sense-env-layout.png)](docs/previews/nicla-rev-c-carrier-sense-env-layout.png) |
| [Prototyping shield](hardware/Shield-Prototype/) | [![Prototyping shield populated 3D view](docs/previews/Shield-Prototype-top.jpg)](docs/previews/Shield-Prototype-top.jpg) | [![Prototyping shield component-side PCB layout](docs/previews/nicla-rev-c-shield-prototype-layout.png)](docs/previews/nicla-rev-c-shield-prototype-layout.png) |
| [Blank workspace shield](hardware/Shield-Blank/) | [![Blank workspace shield populated 3D view](docs/previews/Shield-Blank-top.jpg)](docs/previews/Shield-Blank-top.jpg) | [![Blank workspace shield component-side PCB layout](docs/previews/nicla-rev-c-shield-blank-layout.png)](docs/previews/nicla-rev-c-shield-blank-layout.png) |

## Stack enclosures

Print the base and removable open bezel for your Nicla model and carrier revision. The compact S1 frame holds the carrier with either compact S1 shield. Use the wider frame for the larger family shields. Dimensions are nominal and exclude fasteners. The stack clearances were checked in CAD. Printed fit still awaits physical testing.

| Compact S1 carrier enclosure | Nicla shield stack enclosure |
| --- | --- |
| [![Vision S1 fully seated in its compact frame](docs/previews/vision-s1-compact-frame.png)](docs/previews/vision-s1-compact-frame.png) | [![Vision Rev D seated with the prototyping shield and open bezel](docs/previews/vision-rev-d-seated-stack.png)](docs/previews/vision-rev-d-seated-stack.png) |
| **78.6 × 66.6 × 21.2 mm.** Choose the model-specific base and bezel. The Voice frame has a side microphone inlet. Sense ME and Sense Env have dedicated airflow openings. | **117.3 × 66.6 × 21.2 mm.** S1 shield bases support the far side of the shield. The Vision Rev D uses a relieved bezel so the cartridge lifts clear. |
| [Printable STLs](docs/Board-downloads.md#compact-enclosures) · [Assembly guides](docs/Board-downloads.md#assembly-and-fit) · [CAD and source](docs/Board-downloads.md#compact-enclosures) | [Printable STLs](docs/Board-downloads.md#shield-stack-enclosures) · [Assembly guides](docs/Board-downloads.md#assembly-and-fit) · [CAD and source](docs/Board-downloads.md#shield-stack-enclosures) |

## Source and licenses

Arduino supplied the Nicla module geometry and documentation. KiCad library material carries CC BY-SA 4.0 with the KiCad exception. The original Green Shoe Garage files have no project-wide publication license specified. [Attribution](NOTICE.md) · [Manufacturer sources](reference/source-manifest.csv) · [KiCad license and exception](reference/KiCad-Library-License.txt) · [Release checksums](SHA256SUMS).
