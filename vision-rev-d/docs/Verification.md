# Vision Rev D verification

| Check | Carrier | Cartridge |
| --- | --- | --- |
| Reopen individual KiCad ZIP and compare schematic / PCB in KiCad 9 | ERC 0, DRC 0, footprint errors 0, unconnected pads 0 | ERC 0, DRC 0, footprint errors 0, unconnected pads 0 |
| Fabrication copper | 47 named bench nets on four layers | 18 named routes on two layers. Nine CL1 main-post lands stay separate. |
| Exported drill coordinates and plating | 267 plated, 4 non-plated | 45 plated |
| Solder mask | All 227 footprint pad centres open on both faces | All 45 pad centres open on both faces |
| Module mating | 18 female contacts on AUX1 | All 18 male contacts register to their same-numbered socket at nominal XY. Seated insertion 4.48 mm. |

The copper test operates on the actual Gerber/drill ZIPs. It rasterizes positive copper at 0.03125 mm per pixel, joins copper between layers only at plated drill hits, and compares the resulting pad groups to the schematic netlist. Each required group's pads must form one conductor, and separate groups must remain isolated. The profile and hole coordinates are compared against the extracted native project. KiCad DRC supplies the continuous-geometry check. Both OSH Park packages were also inspected for file types, stack order, drill plating, outlines and nonempty artwork. [Carrier reports](../verification/Vision-Carrier-D) · [Cartridge reports](../verification/Vision-Cartridge-D) · [Mask checks](../verification/Mask-openings.json)

The end-to-end matrix covers all 47 bench positions, including the native B8 NC, reserved C8 and eleven spare E positions. A separate list of native contact numbers checks the 18 pickup assignments. The test checks carrier-to-cartridge pad registration, jumper, screw-terminal and stack lands, and both shared shields’ underside-to-top numbering. The shared shields retain their previously inspected Gerbers. For each native fin or test point the soldered lead remains a physical acceptance item. [47-position result](../verification/End-to-end.csv) · [Native source and voltage map](Vision-Rev-D-pin-map.csv) · [Shared shield fabrication checks](../../verification/README.md)

Both inner layers carry signals. The minimum measured distance from a plated drill barrel to unrelated inner-layer copper is 0.445 mm, above the 0.254 mm design requirement used here. The trace worksheet estimates copper resistance between AUX1 and each bank landing using nominal layer copper. For example, D3 VBAT is approximately 0.31 Ω one way on this segment, or about 31 mV at 100 mA. Add the return path, device leads, contacts and bank wiring when estimating delivered voltage. [Inner clearance results](../verification/Inner-clearance.json) · [Resistance worksheet](../verification/Trace-length-and-drop.csv) · [OSH Park four-layer service](https://docs.oshpark.com/services/four-layer/)

The STEP interference check used both shared shields, the existing base, the revised bezel and nominal installed hardware. The added cartridge and plug clear a 20 mm vertical lift. The 196 access gauges cover screwdrivers and wire entry at all 47 terminals, jumper and shield-pad approach, three native plugs, camera, ToF, microphone, reset and U.FL snap access. The changed rigid solids intersect none of these gauges. Both new STL files were reopened at millimetre scale with closed, consistently wound meshes. [Mating and swept clearance](../verification/Mechanical.json) · [Access gauge results](../verification/Access.json) · [Reopened mesh measurements](../verification/Print-meshes.json)

## First-article checks

| Pending test | What resolves it |
| --- | --- |
| Live Flux import and OSH Park CAM review | Import each native ZIP into Flux and compare net count, footprints, underside pin 1 and routing layers. Load the individual CAM ZIP in the correct two- or four-layer service and inspect the profile, window, solder mask and plated holes. |
| New bezel and AUX gauge on the H2S | Slice in the actual PETG profile, inspect first layer and pockets, print one set and measure the effective pin-setting depth, fastener fit and bezel clearance. |
| Three-way docking, soldering and flexible harness | Dry-fit with actual parts. Check key lead, insertion, clearances above CL1, fillet height and cable bends. Prove native-to-terminal and native-to-shield continuity after soldering. Repeat removal and seating with each shield. |
| Electrical and sensor performance | Begin with USB only. Verify rail polarity, voltage drop at intended load, reset and SWD at intended clock. Check real plugs, driver tip, camera field, ToF, microphone and radio on the dressed assembly. |
