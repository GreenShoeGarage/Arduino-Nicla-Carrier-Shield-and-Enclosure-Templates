# Nicla compatibility and source decisions

Arduino's hardware index lists Sense ME, Vision, Voice and Sense Env under Nicla. The four SKUs use two 2.54 mm rows with eight and nine full holes, on 20.32 mm centres across the module. A full hole and its adjacent castellation belong to the same numbered contact. The eight smaller fins interleaved along J2 are independent contacts. The four carrier variants have permanent post mounts and model-specific legends, harnesses and CAD assemblies. Only the two unmodified, passive shields are interchangeable across the four.

| Module | Physical orientation, as viewed from the top | J1/J2 logic and power | Fins, auxiliary connectors and sensor clearance |
| --- | --- | --- | --- |
| Sense ME · ABX00050 | J1 left, J2 right, USB and underside ESLOV south. Battery pads north. | B6 ground, B7 programmable I/O reference, B9 VIN 3.5–5.5 V input. Digital I/O follows 1.8–3.3 V VDDIO_EXT. A7/A8 ADC working range 0–1.8 V. | P1/P2 BHI SWD, P3/P4 ANNA SWD, P5 reset, P6/P8 SAMD11 SWD, P7 1.8 V sense. Keep the top face open over pressure/gas sensors. ANNA antenna occupies the north side. |
| Vision · ABX00051 | Same main rows and south-facing Micro-USB. Camera flex extends 8.66 mm north. U.FL is on the top, toward the south. | B6/B7/B9 as above. A2 is a third ADC input, where ME and Voice have NC. Use 0–1.8 V for the analog working range. | P1/P2 are the 1.8 V PMIC bus. P3–P6 are STM32 debug/reset/SWO. P7 is 1.8 V sense. P8 is factory VOTP. Keep J8 and the attached camera, ToF, microphone and U.FL accessible. |
| Voice · ABX00061 | Same main rows. Micro-USB and external-mic FFC face south. J4 and J5 are underneath. | B6/B7/B9 as for Sense ME. A2 is NC. ADC and ANNA debug use 1.8 V. SAMD11 debug uses 3.3 V. | P1/P2 have DNP links on the published schematic. Preserve bare positions. Keep the microphone bore and native PDM flex clear. ANNA antenna occupies the north side. |
| Sense Env · ABX00089 | Same 8/9 main rows. J3 is the top-side PMOD land pattern at the south edge. ESLOV is below. The board has thermal isolation slots and no mounting holes. | Fixed 3.3 V I/O. B5 is external reset. B7 is regulated 3.3 V output or an external regulated bypass input. B9 is a 2.3–6.5 V input and shares VESLOV. A2 is AN007. | P3 SWDIO, P4 SWCLK, P5 reset. Other fins are NC. J3 has two rows of six and duplicates several header signals. Open the air path above U1/U2/U3 and leave the thermal slots clear. No onboard radio or USB receptacle. |

### How to read a footprint

Use the USB/ESLOV/PMOD edge as **south**, regardless of how the manufacturer's drawing is rotated. Pin 1 on both long headers is at the south end. From the top J1 is on the left. Looking straight at the underside with south still down places J2 on the left. P1 is the first fin between J2.1 and J2.2. P8 is between J2.8 and J2.9. The CAD places module drawing origin (southwest) at KiCad (6.11, 66.00) mm. Local STEP +Y points north, toward decreasing PCB Y. The square land marks each bench bank's electrical pin 1.

Every physical lane remains independent in the carrier and shield. Several lanes become common **inside the module**. These include GND, battery pads and battery plug, and I²C pins on ESLOV and the long header. On Sense Env, J3 routes P100/P101 and also duplicates ground and VCC. Treat one powered lane as energising all aliases. The pin maps list each contact individually. On all four carriers the A–E labels describe physical positions. A populated custom shield inherits that module's voltage limits and must be marked with the intended SKU before reuse.

### Disagreements resolved or held open

| Source discrepancy | Decision in Rev A | Check on the bench |
| --- | --- | --- |
| J3 battery pads on ME/Vision/Voice are reversed in the datasheet connector table relative to the connector schematic and full pinout. | J3.1 NTC, J3.2 VBAT. J4.1 VBAT, J4.2 NTC, J4.3 GND. D1–D5 preserve these five contacts separately. | Unpowered, verify D2–D3 and D1–D4 before fitting a cell. |
| ME and Voice full-pinout pictures associate SAMD11 pin aliases inconsistently with debug signal names. | Connector and SAMD11 schematics trace P6 to SWDIO/PA31 (U1 pin 20) and P8 to SWCLK/PA30 (U1 pin 19). Both use the debug device's 3.3 V domain. | On an unconfirmed board revision, check continuity to the named U1 pins or use a current-limited high-impedance debug fixture. |
| Voice datasheet lists BMI_SWDIO/BMI_SWDCLK at P1/P2. The full pinout calls these NC. | The connector schematic has DNP R47 from P1 to NDP_VDDOTP and DNP R39 from P2 to +1V1. C1/C2 remain isolated from the module. Vision C8 likewise remains isolated from VOTP. | Check R47/R39 population and revision before changing either lane. Keep Vision P8 open. |
| Sense Env datasheet §6 prose says 28.86 mm square. Its dimensioned figure, family page and imported STEP body say 22.86 mm square. | Fit uses 22.86 × 22.86 mm and the figure's 20.32 mm row centres. The slots are sensor features. | Place the unpowered module on the full-scale template and verify the 8/9 post pattern. |
| ME analog names differ across schematic and user-facing materials. The three variable-domain boards describe ADC tolerance separately from useful ADC range. | A7/A8 use ADC2/ADC1 on ME and Voice, A1/A0 on Vision. Vision A2 is also analog. All three use a conservative 1.8 V ADC working range. | Confirm the ADC full-scale value with a known input before calibrating measurements. |
| ME schematic shows R36/R37 as 10 kΩ pullups toward VESLOV and links R38/R39 to the external I²C bus. | B1/B2 and D8/D9 share SCL/SDA on the host in the documented configuration. Idle high can depend on the fitted links and ESLOV source. | With a 5 V ESLOV host, measure idle high with no peripheral attached. Compare with the intended peripheral's rating. |
| The Sense ME STEP omits named U3/U6 solids. | The full board-top air column is kept open. The datasheet's top-side placement drawing identifies both sensors. | Inspect actual package locations, then compare pressure/gas response with the enclosure removed. |

### Source set

The [source manifest](../reference/source-manifest.csv) records a URL and SHA-256 for each of the 16 Arduino files inspected. Each carrier includes the actual Arduino STEP it uses in its local models folder.

| SKU | Pinout | Connector schematic | Datasheet | Mechanical CAD |
| --- | --- | --- | --- | --- |
| ABX00050 | [Full pinout](https://docs.arduino.cc/resources/pinouts/ABX00050-full-pinout.pdf) | [Sheet 2 of 7](https://docs.arduino.cc/resources/schematics/ABX00050-schematics.pdf) | [Datasheet](https://docs.arduino.cc/resources/datasheets/ABX00050-datasheet.pdf) | [STEP](https://docs.arduino.cc/resources/models/ABX00050-step.zip) |
| ABX00051 | [Full pinout](https://docs.arduino.cc/resources/pinouts/ABX00051-full-pinout.pdf) | [Sheets 5 and 7 of 8](https://docs.arduino.cc/resources/schematics/ABX00051-schematics.pdf) | [Datasheet](https://docs.arduino.cc/resources/datasheets/ABX00051-datasheet.pdf) | [STEP](https://docs.arduino.cc/resources/models/ABX00051-step.zip) |
| ABX00061 | [Full pinout](https://docs.arduino.cc/resources/pinouts/ABX00061-full-pinout.pdf) | [Sheet 5 of 7](https://docs.arduino.cc/resources/schematics/ABX00061-schematics.pdf) | [Datasheet](https://docs.arduino.cc/resources/datasheets/ABX00061-datasheet.pdf) | [STEP](https://docs.arduino.cc/resources/models/ABX00061-step.zip) |
| ABX00089 | [Full pinout](https://docs.arduino.cc/resources/pinouts/ABX00089-full-pinout.pdf) | [Sheet 2 of 4](https://docs.arduino.cc/resources/schematics/ABX00089-schematics.pdf) | [Datasheet](https://docs.arduino.cc/resources/datasheets/ABX00089-datasheet.pdf) | [STEP](https://docs.arduino.cc/resources/models/ABX00089-step.zip) |

The functional reference was Green Shoe Garage's UNO R4 Bench Breakout, Companion Shield and Blank Shield in the Arduino-MKR-UNO-R4-PCBs project. Its separate jumper and terminal access, underside sockets, top solder pads and open bezel carry over. Nicla header positions, stack geometry and power assignments come from the documents above. [Arduino hardware index](https://docs.arduino.cc/hardware/)
