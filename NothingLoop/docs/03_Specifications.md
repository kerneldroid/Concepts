# Product specification · Revision 2

**Nominal** covers the intended body and screen dimensions. **Measured** refers to Blender geometry. **Target** is a product choice that needs supplier or prototype confirmation. The separate fit study reserves space for selected parts.

## Mechanical design

| Parameter | Value | Status |
|---|---|---|
| Body, height × width × depth | 155.60 × 72.00 × 8.40 mm | Nominal, excluding protrusions |
| Body corner radius | 12.00 mm | Modelled |
| Active area, height × width | 152.00 × 68.40 mm | Modelled |
| Screen corner radius | 10.20 mm | Modelled |
| Straight border including rail | 1.80 mm on each side | Derived from body and active area |
| Rear camera pitch | 19.00 mm | Modelled |
| Camera guard above rear datum | 2.20 mm | Measured to Z +6.402 mm |
| Fastener index above rear datum | 2.31 mm | Measured to Z +6.513 mm |
| Resting web above rear datum | 2.38 mm | Measured, excluding stitches |

Use 8.4 mm only for the nominal body. The highest parts of the grip and camera do not share one plane. The earlier embedded note lists the camera maximum as 2.22 mm. The polished land in the supplied mesh gives 2.202 mm relative to the nominal back.

## Proposed hardware

| Subsystem | Target | Reason or trade-off |
|---|---|---|
| Platform | MediaTek Dimensity 7500, 5G | Selected for the proposed memory, display and 4K30 capture targets |
| Memory | 8 GB LPDDR5, 128 GB UFS 3.1 | One base configuration limits inventory and cost exposure |
| Display | 6.56-inch OLED, 1080 × 2400, 120 Hz, about 401 ppi | A narrower phone than the 78 mm CMF Phone 2 Pro reference |
| Main | OMNIVISION OV64C, 64 MP, 1/1.7-inch, 24 mm equivalent, f/1.8, proposed OIS | Prioritize the main camera. A 2× view uses a crop |
| Second rear | OV13B, 13 MP, ultrawide optics proposed | Separate lens and calibration needed. Field of view undecided |
| Front | OV13B, 13 MP, fixed focus | Same sensor family, separate compact assembly |
| Battery | 5,500 mAh silicon-carbon target, 45 W wired charging | Packaging, thermal envelope and charging curve unverified |
| Other | NFC, stereo speakers, USB-C, nano-SIM | Port and tray are visualized. Electrical details remain open |

![Camera assembly](../Reference/Loop-Optics.avif)

## Camera fit

| Assembly | Supplier example in mm | Concept allocation in mm |
|---|---|---|
| OV64C | 11.80 × 11.30 × 6.65 | 13.40 × 13.40 × 7.65 |
| OV13B rear | 8.50 × 8.50 × under 5 | 9.20 × 9.20 × 5.50 |
| OV13B front | 6.40 × 7.20 × under 4 | 6.40 × 7.20 × 3.98 |

The extra main-camera envelope is a provisional allowance for stabilization. The front allocation has little room for supplier variation. A 9.26 mm sensor diagonal and 24 mm equivalent focal length imply about 5.14 mm physical focal length and a 2.85 mm entrance pupil at f/1.8. The visible glass, metal rings and entrance pupil have different diameters. The renderer uses illustrative optical elements.

## Packaging and cost

The battery envelope is 64 × 94 × 5 mm or 30.08 cm³. At an assumed 3.88 V, 5.5 Ah corresponds to 21.34 Wh. This requires roughly 709 Wh/L across the allocated box. Any space spent on protection, tabs or clearance raises the required cell density. The 5,000–5,500 mAh label in scene 12 records the range considered.

For a UK scenario, £299 including 20% VAT gives £249.17 ex VAT. A hypothetical channel deduction of 10% leaves £224.25. At a target 20% gross margin on that revenue the maximum unit cost is £179.40. This calculation does not establish actual cost or profitability. Obtain quotes, yields, logistics and warranty costs, and a volume forecast before making a business case.

Mass, ingress rating, exact panel supplier, maximum brightness, charging time, battery life, firmware support, launch date and production pricing remain unspecified.
