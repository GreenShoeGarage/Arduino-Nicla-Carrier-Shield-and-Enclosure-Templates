# Green Shoe Garage Arduino Nicla Bench System

Five carrier options cover four Nicla models. Each brings contacts to labeled 2.54 mm male jumper pins and side-entry screw terminals. Two interchangeable shields plug into the carrier on underside female headers. Choose a model below. The Vision has a one-board option for its side headers and a two-board option for its auxiliary signals.

| Family | Base board | Prototyping shield | Blank workspace shield |
| --- | --- | --- | --- |
| **Nicla Sense ME** · ABX00050 | [Rev C · Sense ME carrier](hardware/Carrier-Sense-ME/). Keyed sockets and a Sense ME harness. [Downloads](downloads/Carrier-Sense-ME/) · [Frame](mechanical/) | [27 × 8 isolated holes](hardware/Shield-Prototype/) | [69.45 × 20.00 mm workspace](hardware/Shield-Blank/) |
| **Nicla Vision** · ABX00051 | [S1 · side headers only](vision-side-headers/README.md). One two-layer PCB for 17 positions. [Downloads](vision-side-headers/downloads/Vision-Side-Headers/) · [Frames](vision-side-headers/README.md#choose-the-frame) | [Prototyping shield](hardware/Shield-Prototype/) · A/B only | [Blank shield](hardware/Shield-Blank/) · A/B only |
| **Nicla Vision** · ABX00051 | [Rev D · main and auxiliary contacts](vision-rev-d/README.md). Four-layer carrier plus removable two-layer cartridge. [Carrier ZIPs](vision-rev-d/downloads/Vision-Carrier-D/) · [Cartridge ZIPs](vision-rev-d/downloads/Vision-Cartridge-D/) · [Frame](vision-rev-d/README.md#layout-and-enclosure) | [Prototyping shield](hardware/Shield-Prototype/) | [Blank shield](hardware/Shield-Blank/) |
| **Nicla Voice** · ABX00061 | [Rev C · Voice carrier](hardware/Carrier-Voice/). Keyed sockets and a Voice harness. [Downloads](downloads/Carrier-Voice/) · [Frame](mechanical/) | [Prototyping shield](hardware/Shield-Prototype/) | [Blank shield](hardware/Shield-Blank/) |
| **Nicla Sense Env** · ABX00089 | [Rev C · Sense Env carrier](hardware/Carrier-Sense-Env/). Keyed sockets and a Sense Env harness with PMOD leads. [Downloads](downloads/Carrier-Sense-Env/) · [Frame](mechanical/) | [Prototyping shield](hardware/Shield-Prototype/) | [Blank shield](hardware/Shield-Blank/) |

## Nicla Vision carrier options

[S1 fit drawing and pin card (PDF)](vision-side-headers/docs/Fit-and-pin-card.pdf) · [Rev D wiring and fit drawing (PDF)](vision-rev-d/docs/Vision-D-wiring-and-fit.pdf) · [Rev D assembly and first power](vision-rev-d/docs/Assembly.md)

[![Nicla Vision fully seated in its Rev D female sockets beside the shield, then lifted with its cartridge](vision-rev-d/docs/Vision-D-seated-and-lifted.png)](vision-rev-d/docs/Vision-D-seated-and-lifted.png)

**S1** takes the eight J1 and nine J2 side-header positions, including native NC at B8. All 17 go to the jumper bank, screw terminals and shield banks A and B. The 66.6 × 58.0 mm carrier needs only the two module headers. [S1 pin map](vision-side-headers/docs/Side-header-pin-map.csv) · [S1 assembly](vision-side-headers/README.md#assemble-and-power-up)

**Rev D** adds 18 auxiliary contacts through a third socket. Ten soldered pickup leads and two JST pigtails stay on the removable cartridge. Carrier copper connects each auxiliary socket position to its jumper, terminal and shield header. C8 is reserved for factory VOTP and stays isolated from the module. E2–E12 are spares. [Rev D pin map](vision-rev-d/docs/Vision-Rev-D-pin-map.csv) · [Cartridge wiring list](vision-rev-d/docs/Cartridge-wiring.csv)

<details>
<summary>Follow C3 (SWDIO) from the Vision to its screw terminal and shield pad</summary>

The signal starts at native J2 fin P3, passes through cartridge land L1.3 and mating pins AUX2.3/AUX1.3, and reaches W3.3, jumper J3.3, screw terminal TB3.3 and shield header H3.3. The underside shield socket X3.3 feeds top pad P3.3.

[![Rev D carrier with the SWDIO copper path highlighted](vision-rev-d/docs/Vision-Carrier-D-C3.png)](vision-rev-d/docs/Vision-Carrier-D-C3.png)

</details>

## Open a board

Extract the repository and open the chosen board’s `.kicad_pro` in KiCad 9. Launch the schematic or PCB editor from the project window. Keep the board directory together so KiCad can resolve its local symbols, footprints and STEP models.

For Flux, choose **Import → Project** and select the individual KiCad ZIP. For OSH Park, use the Gerber and drill ZIP for that PCB. The Vision Rev D carrier uses four copper layers. The cartridge, S1, Rev C carriers and both shields use two. Live Flux import and the OSH Park upload previews remain unverified. [Flux import guide](https://docs.flux.ai/Introduction/kicad-to-flux)

| Board | Editable project | Gerbers and drills | Drawing and parts |
| --- | --- | --- | --- |
| [Sense ME carrier · Rev C](hardware/Carrier-Sense-ME/) | [KiCad / Flux ZIP](downloads/Carrier-Sense-ME/Carrier-Sense-ME-KiCad-Flux.zip) | [OSH Park ZIP](downloads/Carrier-Sense-ME/Carrier-Sense-ME-OSH-Park.zip) | [Schematic PDF](docs/drawings/Carrier-Sense-ME-schematic.pdf) · [BOM](hardware/Carrier-Sense-ME/BOM.csv) |
| [Vision side-header carrier · S1](vision-side-headers/hardware/Vision-Side-Headers/) | [KiCad / Flux ZIP](vision-side-headers/downloads/Vision-Side-Headers/Vision-Side-Headers-KiCad-Flux.zip) | [OSH Park ZIP](vision-side-headers/downloads/Vision-Side-Headers/Vision-Side-Headers-OSH-Park.zip) | [Schematic PDF](vision-side-headers/docs/Vision-Side-Headers-schematic.pdf) · [BOM](vision-side-headers/hardware/Vision-Side-Headers/BOM.csv) |
| [Vision carrier · Rev D](vision-rev-d/hardware/Vision-Carrier-D/) | [KiCad / Flux ZIP](vision-rev-d/downloads/Vision-Carrier-D/Vision-Carrier-D-KiCad-Flux.zip) | [OSH Park ZIP](vision-rev-d/downloads/Vision-Carrier-D/Vision-Carrier-D-OSH-Park.zip) | [Schematic PDF](vision-rev-d/docs/Vision-Carrier-D-schematic.pdf) · [BOM](vision-rev-d/hardware/Vision-Carrier-D/BOM.csv) |
| [Vision cartridge · Rev D](vision-rev-d/hardware/Vision-Cartridge-D/) | [KiCad / Flux ZIP](vision-rev-d/downloads/Vision-Cartridge-D/Vision-Cartridge-D-KiCad-Flux.zip) | [OSH Park ZIP](vision-rev-d/downloads/Vision-Cartridge-D/Vision-Cartridge-D-OSH-Park.zip) | [Schematic PDF](vision-rev-d/docs/Vision-Cartridge-D-schematic.pdf) · [BOM](vision-rev-d/hardware/Vision-Cartridge-D/BOM.csv) |
| [Voice carrier · Rev C](hardware/Carrier-Voice/) | [KiCad / Flux ZIP](downloads/Carrier-Voice/Carrier-Voice-KiCad-Flux.zip) | [OSH Park ZIP](downloads/Carrier-Voice/Carrier-Voice-OSH-Park.zip) | [Schematic PDF](docs/drawings/Carrier-Voice-schematic.pdf) · [BOM](hardware/Carrier-Voice/BOM.csv) |
| [Sense Env carrier · Rev C](hardware/Carrier-Sense-Env/) | [KiCad / Flux ZIP](downloads/Carrier-Sense-Env/Carrier-Sense-Env-KiCad-Flux.zip) | [OSH Park ZIP](downloads/Carrier-Sense-Env/Carrier-Sense-Env-OSH-Park.zip) | [Schematic PDF](docs/drawings/Carrier-Sense-Env-schematic.pdf) · [BOM](hardware/Carrier-Sense-Env/BOM.csv) |
| [Prototyping shield](hardware/Shield-Prototype/) | [KiCad / Flux ZIP](downloads/Shield-Prototype/Shield-Prototype-KiCad-Flux.zip) | [OSH Park ZIP](downloads/Shield-Prototype/Shield-Prototype-OSH-Park.zip) | [Schematic PDF](docs/drawings/Shield-Prototype-schematic.pdf) · [BOM](hardware/Shield-Prototype/BOM.csv) |
| [Blank workspace shield](hardware/Shield-Blank/) | [KiCad / Flux ZIP](downloads/Shield-Blank/Shield-Blank-KiCad-Flux.zip) | [OSH Park ZIP](downloads/Shield-Blank/Shield-Blank-OSH-Park.zip) | [Schematic PDF](docs/drawings/Shield-Blank-schematic.pdf) · [BOM](hardware/Shield-Blank/BOM.csv) |

## View PCB files on GitHub

Green Shoe Garage’s Gerber Viewer for GitHub displays an interactive board or schematic on its GitHub file page.

1. Install the Chrome extension. [Gerber Viewer for GitHub](https://chromewebstore.google.com/detail/gerber-viewer-for-github/kjempphffigplmkbpjamikbfgpmdfbfn)
2. Commit the extracted repository folders to GitHub, then open a PCB or schematic from the table below.
3. Zoom in on a connector and toggle copper, silkscreen and outline layers to follow its routing. Open a fabrication ZIP to inspect its Gerbers and drills.

| Board | PCB layout | Schematic |
| --- | --- | --- |
| Sense ME carrier · Rev C | [View PCB](hardware/Carrier-Sense-ME/Carrier-Sense-ME.kicad_pcb) | [View schematic](hardware/Carrier-Sense-ME/Carrier-Sense-ME.kicad_sch) |
| Vision side-header carrier · S1 | [View PCB](vision-side-headers/hardware/Vision-Side-Headers/Vision-Side-Headers.kicad_pcb) | [View schematic](vision-side-headers/hardware/Vision-Side-Headers/Vision-Side-Headers.kicad_sch) |
| Vision carrier · Rev D | [View PCB](vision-rev-d/hardware/Vision-Carrier-D/Vision-Carrier-D.kicad_pcb) | [View schematic](vision-rev-d/hardware/Vision-Carrier-D/Vision-Carrier-D.kicad_sch) |
| Vision cartridge · Rev D | [View PCB](vision-rev-d/hardware/Vision-Cartridge-D/Vision-Cartridge-D.kicad_pcb) | [View schematic](vision-rev-d/hardware/Vision-Cartridge-D/Vision-Cartridge-D.kicad_sch) |
| Voice carrier · Rev C | [View PCB](hardware/Carrier-Voice/Carrier-Voice.kicad_pcb) | [View schematic](hardware/Carrier-Voice/Carrier-Voice.kicad_sch) |
| Sense Env carrier · Rev C | [View PCB](hardware/Carrier-Sense-Env/Carrier-Sense-Env.kicad_pcb) | [View schematic](hardware/Carrier-Sense-Env/Carrier-Sense-Env.kicad_sch) |
| Prototyping shield | [View PCB](hardware/Shield-Prototype/Shield-Prototype.kicad_pcb) | [View schematic](hardware/Shield-Prototype/Shield-Prototype.kicad_sch) |
| Blank workspace shield | [View PCB](hardware/Shield-Blank/Shield-Blank.kicad_pcb) | [View schematic](hardware/Shield-Blank/Shield-Blank.kicad_sch) |

## Routing verification

The released KiCad projects passed ERC, DRC and schematic-to-PCB parity with zero unrouted pads. The fabrication checks reconstructed connections from copper layers and plated drill hits. Module-side leads and connector seating still require continuity checks on an assembled unit.

| Family | Verification report | Continuity checklist | Complete verification package |
| --- | --- | --- | --- |
| Sense ME · Rev C | [Family report](verification/README.md) | [Pin map (CSV)](docs/pinmaps/sense-me.csv) | [Reports and netlist](verification/Carrier-Sense-ME/) |
| Vision · S1 | [S1 report](vision-side-headers/verification/README.md) | [17 contacts (CSV)](vision-side-headers/verification/17-checked-contacts.csv) | [Copper, drill and fit checks](vision-side-headers/verification/) |
| Vision · Rev D | [Rev D report](vision-rev-d/docs/Verification.md) | [47 positions (CSV)](vision-rev-d/verification/End-to-end.csv) | [Carrier and cartridge evidence](vision-rev-d/verification/) |
| Voice · Rev C | [Family report](verification/README.md) | [Pin map (CSV)](docs/pinmaps/voice.csv) | [Reports and netlist](verification/Carrier-Voice/) |
| Sense Env · Rev C | [Family report](verification/README.md) | [Pin map (CSV)](docs/pinmaps/sense-env.csv) | [Reports and netlist](verification/Carrier-Sense-Env/) |
| Shared shields | [Family report](verification/README.md) | [Bench pin cards (PDF)](docs/drawings/Bench-pin-cards.pdf) | [Prototype](verification/Shield-Prototype/) · [Blank](verification/Shield-Blank/) |

The family notes identify pin assignments and physical fits that need a first-article check by model. The earlier Vision Rev C carrier and harness are also available for existing builds. [Compatibility and source decisions](docs/Compatibility.md) · [Earlier Rev C release](Rev-C-reference.md)

## Board gallery

Select a preview to open the full-size image. The layout column shows the component side. Expand each solder-side gallery for the mirrored underside layouts.

### Arduino Nicla Vision

| Board | 3D view | PCB layout |
| --- | --- | --- |
| [Vision side-header carrier · S1](vision-side-headers/hardware/Vision-Side-Headers/) | [![Vision side-header carrier · S1 populated 3D view](vision-side-headers/docs/Populated-top.png)](vision-side-headers/docs/Populated-top.png) | [![Vision side-header carrier · S1 component-side PCB layout](vision-side-headers/docs/Layout-top.png)](vision-side-headers/docs/Layout-top.png) |
| [Vision carrier · Rev D](vision-rev-d/hardware/Vision-Carrier-D/) | [![Vision carrier · Rev D assembled with the prototype shield](docs/previews/vision-rev-d-seated-stack.png)](docs/previews/vision-rev-d-seated-stack.png) | [![Vision carrier · Rev D component-side PCB layout](vision-rev-d/docs/Vision-Carrier-D-all.png)](vision-rev-d/docs/Vision-Carrier-D-all.png) |
| [Vision cartridge · Rev D](vision-rev-d/hardware/Vision-Cartridge-D/) | [![Vision cartridge · Rev D underside with the male AUX2 plug](docs/previews/vision-rev-d-cartridge-underside.png)](docs/previews/vision-rev-d-cartridge-underside.png) | [![Vision cartridge · Rev D component-side PCB layout](vision-rev-d/docs/Vision-Cartridge-D-all.png)](vision-rev-d/docs/Vision-Cartridge-D-all.png) |

<details open>
<summary>Vision solder-side layouts</summary>

| Vision side-header carrier · S1 | Vision carrier · Rev D | Vision cartridge · Rev D |
| --- | --- | --- |
| [![Vision side-header carrier · S1 solder-side layout](vision-side-headers/docs/Layout-bottom.png)](vision-side-headers/docs/Layout-bottom.png) | [![Vision carrier · Rev D solder-side layout](vision-rev-d/docs/Vision-Carrier-D-B-Cu-bottom.png)](vision-rev-d/docs/Vision-Carrier-D-B-Cu-bottom.png) | [![Vision cartridge · Rev D solder-side layout](vision-rev-d/docs/Vision-Cartridge-D-B-Cu-bottom.png)](vision-rev-d/docs/Vision-Cartridge-D-B-Cu-bottom.png) |

</details>

### Arduino Nicla Sense ME, Voice and Sense Env

| Board | 3D view | PCB layout |
| --- | --- | --- |
| [Sense ME carrier · Rev C](hardware/Carrier-Sense-ME/) | [![Sense ME carrier · Rev C populated 3D view](docs/previews/Carrier-Sense-ME-top.jpg)](docs/previews/Carrier-Sense-ME-top.jpg) | [![Sense ME carrier · Rev C component-side PCB layout](docs/previews/nicla-rev-c-carrier-sense-me-layout.png)](docs/previews/nicla-rev-c-carrier-sense-me-layout.png) |
| [Voice carrier · Rev C](hardware/Carrier-Voice/) | [![Voice carrier · Rev C populated 3D view](docs/previews/Carrier-Voice-top.jpg)](docs/previews/Carrier-Voice-top.jpg) | [![Voice carrier · Rev C component-side PCB layout](docs/previews/nicla-rev-c-carrier-voice-layout.png)](docs/previews/nicla-rev-c-carrier-voice-layout.png) |
| [Sense Env carrier · Rev C](hardware/Carrier-Sense-Env/) | [![Sense Env carrier · Rev C populated 3D view](docs/previews/Carrier-Sense-Env-top.jpg)](docs/previews/Carrier-Sense-Env-top.jpg) | [![Sense Env carrier · Rev C component-side PCB layout](docs/previews/nicla-rev-c-carrier-sense-env-layout.png)](docs/previews/nicla-rev-c-carrier-sense-env-layout.png) |

<details>
<summary>Solder-side layouts for these boards</summary>

| Sense ME carrier · Rev C | Voice carrier · Rev C | Sense Env carrier · Rev C |
| --- | --- | --- |
| [![Sense ME carrier · Rev C solder-side layout](docs/previews/nicla-rev-c-carrier-sense-me-bottom-layout.png)](docs/previews/nicla-rev-c-carrier-sense-me-bottom-layout.png) | [![Voice carrier · Rev C solder-side layout](docs/previews/nicla-rev-c-carrier-voice-bottom-layout.png)](docs/previews/nicla-rev-c-carrier-voice-bottom-layout.png) | [![Sense Env carrier · Rev C solder-side layout](docs/previews/nicla-rev-c-carrier-sense-env-bottom-layout.png)](docs/previews/nicla-rev-c-carrier-sense-env-bottom-layout.png) |

</details>

### Interchangeable shields

| Board | 3D view | PCB layout |
| --- | --- | --- |
| [Prototyping shield](hardware/Shield-Prototype/) | [![Prototyping shield populated 3D view](docs/previews/Shield-Prototype-top.jpg)](docs/previews/Shield-Prototype-top.jpg) | [![Prototyping shield component-side PCB layout](docs/previews/nicla-rev-c-shield-prototype-layout.png)](docs/previews/nicla-rev-c-shield-prototype-layout.png) |
| [Blank workspace shield](hardware/Shield-Blank/) | [![Blank workspace shield populated 3D view](docs/previews/Shield-Blank-top.jpg)](docs/previews/Shield-Blank-top.jpg) | [![Blank workspace shield component-side PCB layout](docs/previews/nicla-rev-c-shield-blank-layout.png)](docs/previews/nicla-rev-c-shield-blank-layout.png) |

<details>
<summary>Solder-side layouts for these boards</summary>

| Prototyping shield | Blank workspace shield |
| --- | --- |
| [![Prototyping shield solder-side layout](docs/previews/nicla-rev-c-shield-prototype-bottom-layout.png)](docs/previews/nicla-rev-c-shield-prototype-bottom-layout.png) | [![Blank workspace shield solder-side layout](docs/previews/nicla-rev-c-shield-blank-bottom-layout.png)](docs/previews/nicla-rev-c-shield-blank-bottom-layout.png) |

</details>

The prototyping shield has **27 columns × 8 rows** of individually isolated plated holes on 2.54 mm centers. The blank shield leaves a **69.45 × 20.00 mm** placement rectangle clear on both faces. Both shields have 47 labeled top pads and underside female sockets. On the S1 carrier, 17 of those pads connect to the Vision.

## Stack enclosures

Choose the base and bezel that match the carrier. Dimensions are nominal outer width × depth × height of the printed frame, excluding fasteners and electronics. The CAD checks cover connector and tool access. Physical print and fit tests are pending.

| Sense ME, Voice and Sense Env · Rev C | Vision · Rev D | Vision · S1 |
| --- | --- | --- |
| [![Shared Rev C frame shown in the reference Vision assembly](docs/previews/nicla-rev-c-stack-assembled.jpg)](docs/previews/nicla-rev-c-stack-assembled.jpg) | [![Vision Rev D with cartridge, prototype shield and open bezel](docs/previews/vision-rev-d-seated-stack.png)](docs/previews/vision-rev-d-seated-stack.png) | [![Vision S1 seated in the compact frame without a shield](docs/previews/vision-s1-compact-frame.png)](docs/previews/vision-s1-compact-frame.png) |
| **117.3 × 66.6 × 21.2 mm.** Shared keyed-carrier frame. The photo shows the Rev C reference assembly. | **117.3 × 66.6 × 21.2 mm.** Shared base with a relieved bezel for the cartridge. | **78.6 × 66.6 × 21.2 mm** for the carrier alone. With either shield, use the **117.3 × 66.6 × 21.2 mm** shield base and family bezel. |
| [Base STL](mechanical/Base.stl) · [Bezel STL](mechanical/Open-Bezel.stl) · [Assembly](docs/Assembly.md) · [Editable CAD](mechanical/enclosure.py) | [Base STL](mechanical/Base.stl) · [Rev D bezel STL](vision-rev-d/mechanical/Vision-D-open-bezel.stl) · [Assembly](vision-rev-d/docs/Assembly.md) · [Stack STEP](vision-rev-d/mechanical/Vision-D-assembled.step) | [Compact base STL](vision-side-headers/mechanical/Base-compact.stl) · [Compact bezel STL](vision-side-headers/mechanical/Bezel-compact.stl) · [Shield base STL](vision-side-headers/mechanical/Base-shields.stl) · [Family bezel STL](mechanical/Open-Bezel.stl) · [Assembly and CAD](vision-side-headers/README.md#choose-the-frame) |

[Family hardware BOM](docs/System-BOM.csv) · [Full-scale family fit drawings](docs/drawings/Full-scale-fit-drawings.pdf) · [Rev C exploded stack](docs/previews/nicla-rev-c-stack-exploded.jpg)

## Source and licenses

Arduino supplied the Nicla module geometry and technical drawings. KiCad library material carries CC BY-SA 4.0 with the KiCad exception. The original Green Shoe Garage design files have no project-wide publication license specified. [Source and attribution](NOTICE.md) · [Manufacturer source manifest](reference/source-manifest.csv) · [KiCad license and exception](reference/KiCad-Library-License.txt) · [Release checksums](SHA256SUMS)
