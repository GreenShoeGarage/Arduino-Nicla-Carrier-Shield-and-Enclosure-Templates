# Engineering references

The source manifest covers the four Arduino downloads inspected for each module. SHA-256 values refer to the original downloaded PDF or ZIP. The board projects include the extracted Arduino STEP files. The coordinate table contains component bounding boxes in millimetres in each source STEP's local coordinates. [Official Nicla family index](https://docs.arduino.cc/hardware/) · [Source manifest](source-manifest.csv) · [Source discrepancies and decisions](../docs/Compatibility.md)

| Reference | Use |
| --- | --- |
| [Samtec TSW series](https://www.samtec.com/products/tsw) and [SSW series](https://www.samtec.com/products/ssw) | Ordered pin and socket suffixes, pin pitch, exposed male post, housing height, insertion range and solder tails. |
| [Phoenix Contact 1725711](https://www.phoenixcontact.com/en-us/products/pcb-terminal-block-mpt-05-8-254-1725711) and [KiCad terminal-block library](https://gitlab.com/kicad/libraries/kicad-packages3D/-/tree/9.0.0/TerminalBlock_Phoenix.3dshapes) | MPT-0,5 family, 2.54 mm pitch, side entry and terminal bodies. The four ordered sizes are in the carrier BOMs. |
| [JST SH assembly drawing](https://tlcelectronics.com/amfile/file/download/file/1303/product/8377/) and [JST ACH precrimp lead](https://www.digikey.com/en/products/detail/jst-sales-america-inc/ASACHSACH28W152/6009446) | Keyed ESLOV and battery pigtails. JST part numbers and cut instructions are in the system BOM. |
| [u-blox ANNA-B112 integration manual](https://content.u-blox.com/sites/default/files/ANNA-B112_SysIntegrationManual_UBX-18009821.pdf) | Antenna placement and the final product's RF integration review. The stack checker reserves a local no-solid volume. RF response requires a bench measurement. |
| [Flux KiCad project import](https://docs.flux.ai/Introduction/kicad-to-flux) and [OSH Park KiCad design rules](https://docs.oshpark.com/design-tools/kicad/kicad-design-rules/) | Import packaging and two-layer design and plotting settings. |
| [Bambu Studio](https://github.com/bambulab/BambuStudio) | Slicing used the application's bundled H2S 0.4 machine, H2S Standard 0.20 process and H2S Generic PETG filament definitions. |

The removable dock uses modified TSW male headers, SSW double-row sockets and PK-01-06 polarizers. Both halves of AUX use Micro-Fit 3.0. [Samtec SSW-108-01-G-D](https://www.samtec.com/products/ssw-108-01-g-d) · [Samtec polarizing key](https://www.samtec.com/products/pk-01-06) · [Molex plug series](https://www.molex.com/en-us/products/series-chart/43020) · [Molex receptacle series](https://www.molex.com/en-us/products/series-chart/43025)
