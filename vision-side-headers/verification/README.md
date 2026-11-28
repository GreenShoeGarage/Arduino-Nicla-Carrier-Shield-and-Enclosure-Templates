# Release check · S1

CAD/fabrication data reviewed 2026-11-28. The electrical circuit is a passive fanout using one physical net for each side-header position. No firmware or simulation is needed to establish connectivity.

| Gate | Result |
| --- | --- |
| Source pin order | 8 positions on J1 and 9 on J2 independently matched the Arduino ABX00051 full pinout and manual sections 5.1–5.2. NC is preserved. |
| KiCad 9.0.2, exported ZIP | ERC 0 messages. DRC with schematic parity 0 violations, 0 open pads and 0 footprint errors. Eight schematic connectors with 68 named contact pads across 17 separate nets. |
| Fabrication geometry | Two copper layers. Both physical copper groups and Excellon connections checked at 32 pixels/mm and compared to the native netlist. All 17 end-to-end routes and their registration with both shields passed. Front and back solder mask openings checked, legend clipping checked. |
| OSH Park standard two-layer service | Actual CAM directory and final ZIP passed the two-layer structural checker, each with zero errors and zero warnings. |
| Mechanical CAD | Compact carrier alone and both full-size shield stacks passed rigid interference, access and 20 mm module lift checks. Printed base and bezel in mm, all three new STL files closed and consistently wound. |
| Live import, fabrication and physical use | NOT RUN. Import the native ZIP into Flux and compare pad order, outline and copper layers. Inspect the OSH Park preview before manufacturing. Slice and print the selected enclosure, dry-fit the connectors, test all 17 lanes by meter, and bring up from USB alone. |

[Native electrical and CAM evidence](Vision-Side-Headers) · [Mapped continuity](17-checked-contacts.csv) · [Layer and mask check](Mask-and-silk.json) · [Stack fit](Stack-fit.json) · [Mesh check](Print-meshes.json)
