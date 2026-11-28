# Nicla Vision Rev D · PCB and assembly files

![Seated Vision and cartridge](docs/Vision-D-seated-and-lifted.png)

Fabricate **both boards**. The four-layer carrier holds three female sockets. The two-layer cartridge stays with the Nicla Vision ABX00051. It takes ten soldered pickup leads and two native JST pigtails so that all eighteen auxiliary contacts engage when the module is seated. The family ZIP also includes the shared shields, full mechanical CAD and source generators.

| Board | Source | Fabrication | Schematic | Parts |
| --- | --- | --- | --- | --- |
| Carrier | [KiCad / Flux ZIP](PCBs/Vision-Carrier-D-KiCad-Flux.zip) | [Four-layer OSH Park ZIP](PCBs/Vision-Carrier-D-OSH-Park.zip) | [PDF](docs/Vision-Carrier-D-schematic.pdf) | [BOM](parts/Vision-Carrier-D-BOM.csv) |
| Cartridge | [KiCad / Flux ZIP](PCBs/Vision-Cartridge-D-KiCad-Flux.zip) | [Two-layer OSH Park ZIP](PCBs/Vision-Cartridge-D-OSH-Park.zip) | [PDF](docs/Vision-Cartridge-D-schematic.pdf) | [BOM](parts/Vision-Cartridge-D-BOM.csv) · [Leads](docs/Module-side-cables-BOM.csv) |

Start with [assembly and first power](docs/Assembly.md) and the [wiring and full-scale fit drawing](docs/Vision-D-wiring-and-fit.pdf). C1–C7, D1–D10 and E1 each have a PCB route to the new AUX1 socket. C8 is reserved, and E2–E12 remain spare. The two main sockets retain all 17 physical main contact positions, including native NC B8. [Complete native contact map](docs/Vision-Rev-D-pin-map.csv) · [18-lead map](docs/Cartridge-wiring.csv) · [47-position check](verification/End-to-end.csv)

[Top layout](docs/Vision-Carrier-D-all.png) · [Underside layout](docs/Vision-Carrier-D-B-Cu-bottom.png) · [Highlighted SWDIO route](docs/Vision-Carrier-D-C3.png) · [Print files](print)

The exported boards passed KiCad ERC and DRC, including schematic parity and zero unconnected pads. Independent checks recovered the connections from the Gerbers and drills. The mechanical checks used rigid nominal solids. The physical assembly, cable dressing, live import and first power still need first-article testing. [Verification reports](verification)
