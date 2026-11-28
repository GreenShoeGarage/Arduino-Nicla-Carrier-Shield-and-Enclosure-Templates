# Nicla Vision · Rev D

![The Vision and cartridge lift together. W1, W2 and AUX1 stay on the carrier. The inset shows the open faces of both side-header sockets.](docs/Module-socket-stack.png)

The Vision (Arduino ABX00051) plugs into three female sockets on the carrier. Its two main rows feed banks A and B. The third socket, AUX1, takes eighteen additional contacts from a small cartridge fastened to the Vision. All eighteen run in PCB copper from the socket to their jumper, side-entry screw terminal and shield header. The carrier fits the 108.8 × 58.0 mm bench outline.

**Build both PCBs.** A stock Vision requires one-time preparation. Ten fine leads connect exposed module pads to the cartridge, and two JST pigtails supply the other eight contacts. Once built, the Vision and cartridge lift out together. An unmodified Vision in just W1 and W2 supplies banks A and B only. The shared prototype and blank shields fit the revised carrier.

| PCB | Project for KiCad / Flux import | OSH Park Gerbers and drills | Schematic | Parts |
| --- | --- | --- | --- | --- |
| [Vision carrier](hardware/Vision-Carrier-D) | [Carrier project ZIP](downloads/Vision-Carrier-D/Vision-Carrier-D-KiCad-Flux.zip) | [Four-layer carrier ZIP](downloads/Vision-Carrier-D/Vision-Carrier-D-OSH-Park.zip) | [PDF](docs/Vision-Carrier-D-schematic.pdf) | [BOM](hardware/Vision-Carrier-D/BOM.csv) |
| [Module cartridge](hardware/Vision-Cartridge-D) | [Cartridge project ZIP](downloads/Vision-Cartridge-D/Vision-Cartridge-D-KiCad-Flux.zip) | [Two-layer cartridge ZIP](downloads/Vision-Cartridge-D/Vision-Cartridge-D-OSH-Park.zip) | [PDF](docs/Vision-Cartridge-D-schematic.pdf) | [BOM](hardware/Vision-Cartridge-D/BOM.csv) · [Module leads](docs/Module-side-cables-BOM.csv) |

## Where the circled contacts come from

| Bank | Vision source | Connection to carrier |
| --- | --- | --- |
| A1–A8, B1–B9 | J1 and J2 main signal rows | Module male headers into W1 and W2. B8 reaches the native NC contact. |
| C1–C7 | Seven underside J2 fins. P1 SDA-PMIC, P2 SCL-PMIC, P3 SWDIO, P4 SWCLK, P5 NRST, P6 SWO and P7 1V8 | Seven fine leads to L1.1–7, then through AUX2 / AUX1 positions 1–7. |
| D1–D2 | J3 battery edge pads, NTC and VBAT | Two fine leads to L1.8–9 and socket positions 8–9. |
| D3–D5 | J4 battery connector, VBAT, NTC and GND | Three-contact JST pigtail to L1.10–12 and socket positions 10–12. |
| D6–D10 | J5 ESLOV connector, VESLOV, INT, SCL, SDA and GND | Five-contact JST pigtail to L1.13–17 and socket positions 13–17. |
| E1 | +3V3 test point | One fine sense lead to L1.18 and socket position 18. |
| C8, E2–E12 | C8 corresponds to Arduino’s factory VOTP contact. E2–E12 are spare bench lanes. | Their jumper, terminal and shield positions are preserved. They have no electrical connection to the Vision. Leave VOTP untouched. |

For example, **C3 is SWDIO**. Start at fin J2.P3 on the Vision, follow the lead to L1.3 on the cartridge, then follow the cartridge trace to AUX2.3. This pin seats in carrier AUX1.3. Carrier copper reaches test land W3.3, jumper J3.3, screw terminal TB3.3 and shield header H3.3. The shield's underside X3.3 then reaches top pad P3.3. The native J2.P3 fin and the main J2.3 through-hole are distinct contacts.

[![Only the SWDIO route highlighted from AUX1 to bank C3](docs/Vision-Carrier-D-C3.png)](docs/Vision-Carrier-D-C3.png)

[All 47 positions, voltage domains and native-only interfaces](docs/Vision-Rev-D-pin-map.csv) · [18-lead wiring list](docs/Cartridge-wiring.csv) · [Printable wiring and 1:1 fit drawing](docs/Vision-D-wiring-and-fit.pdf)

## Layout and enclosure

[![All four carrier copper layers seen from above](docs/Vision-Carrier-D-all.png)](docs/Vision-Carrier-D-all.png)

[![Carrier back copper viewed from the solder side](docs/Vision-Carrier-D-B-Cu-bottom.png)](docs/Vision-Carrier-D-B-Cu-bottom.png)

[Front copper](docs/Vision-Carrier-D-F-Cu.png) · [Inner 1](docs/Vision-Carrier-D-In1-Cu.png) · [Inner 2](docs/Vision-Carrier-D-In2-Cu.png) · [Cartridge top](docs/Vision-Cartridge-D-all.png) · [Cartridge underside](docs/Vision-Cartridge-D-B-Cu-bottom.png)

Use the shared PETG base and the Vision D bezel with the inside corner relieved for the cartridge. The full stack STEP shows the proto shield installed. The mechanical check also used the blank shield. [Base STL](../mechanical/Base.stl) · [Bezel STL](mechanical/Vision-D-open-bezel.stl) · [Bezel STEP](mechanical/Vision-D-open-bezel.step) · [18-pin gauge STL](mechanical/AUX-18-pin-setting-gauge.stl) · [Parametric enclosure change](tools/assembly.py) · [Stack STEP](mechanical/Vision-D-assembled.step)

## Build and verification

Start with the wiring drawing and verify all eighteen pickups on the unpowered assembly. The PCB checks prove the manufactured copper path represented by the artwork. The installer supplies the connections between native Vision pads and L1. Check these on the physical build. [Assembly and first power](docs/Assembly.md) · [Verification and first-article checks](docs/Verification.md) · [Reproduction notes](tools/README.md)

Source drawings identify the separate J2 contacts, connector polarity and reserved VOTP pad. The connector drawings provide mating dimensions. [Arduino full pinout](https://docs.arduino.cc/resources/pinouts/ABX00051-full-pinout.pdf) · [Arduino schematic](https://docs.arduino.cc/resources/schematics/ABX00051-schematics.pdf) · [Arduino datasheet](https://docs.arduino.cc/resources/datasheets/ABX00051-datasheet.pdf) · [Samtec SSW socket](https://www.samtec.com/products/ssw-109-01-g-d) · [Samtec TSW header](https://www.samtec.com/products/tsw-109-07-g-d)
