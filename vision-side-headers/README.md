# Nicla Vision side-header carrier · S1

![Nicla Vision seated in the two carrier sockets with the A and B jumper and terminal banks exposed](docs/Populated-top.png)

This is a **single two-layer PCB for Arduino Nicla Vision ABX00051**. The module’s eight J1 and nine J2 side-header pins plug directly into two top-side female sockets. Each physical position has its own 2.54 mm male jumper, side-entry 2.54 mm screw terminal and shield-header contact. The PCB measures **66.6 × 58.0 mm**. The full-coverage Rev D carrier measures 108.8 × 58.0 mm.

The only soldering on the Vision is the pair of mating side headers. No auxiliary cartridge or pigtails are used. Debug fins, test points, the battery and ESLOV signals are available at their native locations. The USB, camera and RF connections also stay on the module. For carrier terminals on the additional contacts, choose the [full-coverage Vision design](../vision-rev-d/README.md).

| Board files | Downloads |
| --- | --- |
| Editable CAD, orderable parts and schematic | [KiCad project ZIP for Flux import](downloads/Vision-Side-Headers/Vision-Side-Headers-KiCad-Flux.zip) · [Native project folder](hardware/Vision-Side-Headers) · [BOM](hardware/Vision-Side-Headers/BOM.csv) · [Schematic PDF](docs/Vision-Side-Headers-schematic.pdf) |
| Fabrication | [OSH Park two-layer Gerber and drill ZIP](downloads/Vision-Side-Headers/Vision-Side-Headers-OSH-Park.zip) · [True-scale profile, holes and bench pin card](docs/Fit-and-pin-card.pdf) |
| Electrical and mechanical references | [17-contact map with voltage and direction](docs/Side-header-pin-map.csv) · [Contact-by-contact verification](verification/17-checked-contacts.csv) · [Populated board STEP](mechanical/Vision-Side-Headers.step) · [Solder-side render](docs/Populated-bottom.png) |

## PCB layout

![Component-side copper, factory solder mask openings and top legend from the two-layer fabrication ZIP](docs/Layout-top.png)

![Actual back copper and back legend viewed from the solder side](docs/Layout-bottom.png)

W1 and W2 receive the Vision’s male side headers. The outboard row on each carrier socket serves the mechanical key and is electrically isolated. J1/J2 on the **carrier** are the separate jumper banks. TB1/TB2 are the screw terminals. H1/H2 are the dedicated shield headers. Position 1 on each **module** row is nearest its USB edge. The north-side terminal bank is rotated 180° so B1 is at the right in the top view. The square pad marks position 1.

| Module pins | Bank | Pin order, starting at position 1 |
| --- | --- | --- |
| J1.1–J1.8 | A1–A8 | D0/LPIO0, A2, SS/CS, COPI, CIPO, SCK, A1, A0 |
| J2.1–J2.9 | B1–B9 | SDA, SCL, D1/TX, D2/RX, D3, GND, VDDIO_EXT, NC, VIN |

B8 has its own copper route and bench positions. The contact on the Vision is NC. For example, terminal TB2.9 carries VIN through the same copper net as J2.9, H2.9 and W2.9 on the carrier. W2.9 mates to native J2.9. On a family shield H2.9 mates with underside X2.9 and reaches top pad P2.9. VIN is an input to the Vision. The carrier adds no level shifting or power conversion. [Arduino full pinout](https://docs.arduino.cc/resources/pinouts/ABX00051-full-pinout.pdf) · [Datasheet, sections 2 and 5](https://docs.arduino.cc/resources/datasheets/ABX00051-datasheet.pdf) · [Arduino schematic](https://docs.arduino.cc/resources/schematics/ABX00051-schematics.pdf)

## Choose the frame

[![Vision lifted with both male header strips above the W1 and W2 carrier sockets](docs/Module-socket-stack.png)](docs/Module-socket-stack.png)

| Configuration | Printed parts | Size and use |
| --- | --- | --- |
| Carrier with or without a [compact S1 shield](../compact-shields/README.md) | [Compact base](mechanical/Base-compact.stl) · [Compact open bezel](mechanical/Bezel-compact.stl) | 78.6 × 66.6 × 21.2 mm assembled, excluding screws and electronics. [Compact stack STEP](mechanical/Compact-stack.step) |
| Carrier with a family shield | [Side-header shield base](mechanical/Base-shields.stl) · [Standard family open bezel](../mechanical/Open-Bezel.stl) | 117.3 × 66.6 × 21.2 mm. The revised base locates all four carrier holes and provides two insulating rests beneath the shield’s far-side socket bodies. [Prototype](../downloads/Shield-Prototype) · [Blank](../downloads/Shield-Blank) |

When using any of these shields, mate X1/X2 to H1/H2. Only shield banks A and B reach the Vision through this carrier. The full-width shields also have X3/X4/X5, which have no electrical mates on the S1 carrier. With a full-width shield, install the far-side sockets to engage the two insulating rests in the wider base. The compact S1 shields use only X1 and X2. Both bases use four M3 × 10 PCB screws, four M3 × 8 bezel screws and eight M3 hex nuts. [Editable frame source](tools/frame.py) · [Mechanical STEP and STL files](mechanical)

## Assemble and power up

1. Order the S1 PCB using the standard 1.6 mm OSH Park two-layer service. Confirm the open fork on the module side, the 17 contact positions at each type of breakout, and four non-plated mounting holes in the order preview. For Flux, import the separate KiCad project ZIP. [OSH Park two-layer service](https://docs.oshpark.com/services/two-layer/)
2. Solder W1/W2 on the carrier top with the openings facing up. Code W1 by leaving outboard cavities 1, 4 and 8 open, and blocking the other five. Block all nine outboard W2 cavities. Install the two jumper rows and both shield headers facing upward. Fit the Phoenix Contact terminals with their wire entries facing outward. [Parts list](hardware/Vision-Side-Headers/BOM.csv) · [8-position terminal](https://www.phoenixcontact.com/en-us/products/printed-circuit-board-terminal-mpt-05-8-254-1725711) · [9-position terminal](https://www.phoenixcontact.com/en-us/products/printed-circuit-board-terminal-mpt-05-9-254-1725724)
3. Use the family’s Vision-coded male headers under the Nicla. Keep three outboard guide pins on J1 at 1, 4 and 8. Set the seventeen electrical pins to the family’s 4.50 ±0.10 mm projection. Gauge the length, registration and key lead before soldering. Match the existing 2.30 mm collar spacer dimension to reproduce the checked stack height. A Vision already prepared with these two headers and **without** the auxiliary cartridge seats directly. [Socket instructions, steps 1–5](../docs/Socket-Assembly.md) · [Printable post gauge](../mechanical/Pin-setting-gauge.stl)
4. For a printed frame, start in Bambu Studio with the H2S, a 0.4 mm nozzle, unfilled PETG, 0.20 mm layers, four walls and 20% gyroid. Orient the flat face down and use mm at 100% scale. Print the separate post-setting gauge at 0.10 mm and measure its effective depth. Select the base and bezel pair in the table above. Fit the nuts before inserting the screws. First-article slicing, printed dimensions and screw fit remain to be checked.
5. With all supplies and the module disconnected, meter each W contact to its J, TB and H position and check adjacent channels for isolation. Add the empty shield if used, confirm each H-to-X-to-P route and verify C/D/E remain isolated from A/B. Test the key with power off, then seat the Vision by applying even pressure to the two headers. Keep the camera flex clear.
6. Begin with USB alone. Confirm enumeration, B6 ground and the configured B7 reference using a high-impedance meter. Use 0–1.8 V as the analog working range. Match driven digital signals to measured VDDIO_EXT. B9 accepts 3.5–5.5 V when using VIN as the sole supply. An externally driven B7 requires the module’s internal I/O regulator to be disabled first. Leave B8 undriven.
7. With final cabling installed, check jumper access, both terminal wire entries, camera image corners, ToF returns, microphone level and antenna operation. Support the shield when inserting parts into its grid.

## Verification

The zipped source was extracted and reopened with KiCad 9.0.2. ERC reported zero errors or warnings. DRC with schematic parity reported zero violations, zero unconnected pads and zero footprint errors. No DRC exclusions are present. The copper audit independently grouped the F.Cu and B.Cu photoplots through the actual plated Excellon hits. It found 17 distinct bench nets, 110 plated holes including vias, and four non-plated holes. The two mask films expose all footprint pad centres. Both legend films were checked against their solder-mask openings. The issued board has no copper planes. [Native and CAM reports](verification/Vision-Side-Headers) · [Mask and legend check](verification/Mask-and-silk.json) · [17-channel result](verification/17-checked-contacts.csv)

The 1 oz copper estimate for the board-only VIN/GND path to and from the screw terminals is 0.123 Ω total, or approximately 12 mV at 100 mA. Connector contacts, solder joints and leads add resistance. Confirm drop and temperature at the intended current on a first article. [Route-by-route estimates](verification/Copper-path-estimates.csv)

Rigid CAD checks cover the compact assembly and both shields in the wider base, including the terminal driver and wire paths, jumper approach, native plugs, reset, camera, ToF, microphone, U.FL access and module lift. Printed parts were reopened as STL meshes. Live Flux import, OSH Park order preview, Bambu Studio slicing, physical mating and powered testing remain first-article steps. [Stack and access results](verification/Stack-fit.json) · [STL checks](verification/Print-meshes.json) · [Build and verification tools](tools/README.md)
