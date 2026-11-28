# Removable Nicla module

![Vision Rev C mating detail. The male pins lift with the Nicla, exposing both carrier sockets. The ring marks pin 1 of each electrical row.](previews/Vision-Rev-C-socket-stack.png)

W1 and W2 are female sockets on the carrier’s **top**. The Nicla carries its own downward-pointing male headers. The 17 inner positions are electrical. On the west side, a second row on the male J1 header carries three isolated mechanical key pins. The east socket’s outer row is blocked against reversed insertion. On the assembled bench the module lifts out independently of the shield and bezel.

[Printable socket key card](drawings/Nicla-socket-key-card.pdf)

## Prepare the two mating halves

Use the south connector edge as the datum. On both the module and the carrier, position 1 of each row is nearest this edge. Identify pin numbers from this datum when the part is upside down.

| Module | Outer pins to retain on the west male strip | Outer W1 socket positions to leave open | AUX housing circuits |
| --- | --- | --- | --- |
| Sense ME · ABX00050 | 1, 3, 8 | 1, 3, 8 | 12 |
| Vision · ABX00051 | 1, 4, 8 | 1, 4, 8 | 10 |
| Voice · ABX00061 | 1, 5, 8 | 1, 5, 8 | 14 |
| Sense Env · ABX00089 | 1, 6, 8 | 1, 6, 8 | 20 |

1. **Carrier sockets.** Install Samtec SSW-108-01-G-D at W1 on the west and SSW-109-01-G-D at W2 on the east. Their openings face up. Solder all tails into the carrier. The 17 outboard pads form 17 separate, electrically isolated copper islands. Use Samtec PK-01-06 polarizers in the five unused W1 outer cavities and all nine W2 outer cavities. Seat them so their stops are flush with the socket mouths. Keep all inner cavities open. Measure the block height and inspect the assembled code.
2. **Male J1.** Start with a Samtec TSW-108-07-G-D, two rows of eight. On the outboard row pull out the five unused pins and retain the three in the table. Clip only their *short, module-facing ends* flush with the top of the plastic collar. The factory mating tips of these three pins project 5.84 mm below the collar. This outboard row overhangs the west side of the Nicla.
3. **Male signal pins.** J1’s inner row carries eight signals. J2 uses a single-row TSW-109-07-G-S carrying nine. Before soldering, support each collar in the [pin-setting gauge](../mechanical/Pin-setting-gauge.stl) with the collar resting on its top face and the three guide pins over through-holes. Press each signal pin axially until its original mating tip projects **4.50 mm ±0.10 mm** below the collar. Print the gauge flat in PETG at 0.10 mm layer height, clear the holes, and verify the 4.50 mm effective depth with a real pin and caliper. Measure all 17 pins. This increases the solder-tail length. Replace a header if its pins are loose, bent or its housing distorts. As an acceptance test, the shortest key must lead the longest signal pin by at least 1.1 mm.
4. **Module soldering.** Fit the two male headers under the *Nicla* with their signal tails through its inner plated holes. A removable **2.30 mm insulating spacer** between the collar and underside laminate leaves a channel for the fine auxiliary wires. Tack opposite ends, check the 20.32 mm row spacing and perpendicularity, then solder the remaining joints. After soldering, trim the signal tails to approximately 3.85 mm above the collar, retaining a visible fillet. Remove the spacer. Collar bottom to pin tip, spacer thickness and parallelism are separate measurements. The nominal module underside is 13.37 mm above the carrier top.
5. **Gauge before use.** With everything unpowered, try an insulated go/no-go fixture or a spare coded header in an empty carrier. The correct header must seat straight and the other codes must stop before the first signal pin reaches a socket mouth. Never push through resistance. Nominal electrical insertion is 4.48 mm with the CAD’s 0.02 mm collar gap, within the socket’s specified 3.68–6.35 mm insertion range. Confirm real retention and repeated mating on a first article.

## Detachable auxiliary harness

J1 and J2 carry 17 of the exposed contacts. The J2 fins, populated test points, battery pads and Sense Env PMOD lands use a separate latching Molex Micro-Fit 3.0 inline pair. Each model uses a distinct housing size. Terminate the module pigtail in the 43020 plug with male contacts. Use the 43025 receptacle with recessed female contacts on the carrier harness. The housing may lie alongside the bench. Only the wires pass through the bezel gate.

Use the cavity number moulded into **each** housing. Wire entry and mating views are mirror images. The harness CSV maps every populated cavity to its Nicla contact, carrier landing and shield pad. Leave Voice cavities 10–14 empty. With both halves disconnected, meter each end to its listed cavity. Mate them and repeat the end-to-end test before installing power. [Auxiliary harness map](Auxiliary-harness.csv) · [Orderable parts](System-BOM.csv)

Use the fine wire listed in the BOM at the module fins and test pads. Route it outboard in the space above the male collar. Splice to the 28 AWG stranded crimp leads away from the pad field. Insulate individual splices and give each harness half its own strain relief. Keep the centre of the fork, sensor faces and antenna zone clear. Assemble the Micro-Fit contacts with the terminal manufacturer’s crimp tooling. The native ESLOV and battery sockets retain their detachable JST pigtails. Flexible wire lengths, splice bulk and plug dressing need to be checked with the actual cables.

## Remove and reinstall

Power down and disconnect USB, debugger, battery and any externally powered terminal leads. Unlatch the AUX inline connector. Release any fitted native JST cables, RF coax or other accessory that ties the module to the bench. Hold the Nicla at its side edges and lift both rows parallel by at least 6 mm to disengage the mating pins. The CAD also checked a full 20 mm straight-up lift with either shield and the bezel installed. Protect the Vision camera flex and avoid pulling the module by its harness.

To reinstall, align both pin-1 ends and check the printed SKU and key pattern. Seat both rows evenly, then reconnect AUX and the required native cables. Complete the continuity and first-power checks in the assembly guide. [Assembly and first power](Assembly.md)
