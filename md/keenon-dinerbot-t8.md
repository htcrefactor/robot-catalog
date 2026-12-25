# KEENON Robotics DINERBOT T8

> Slim restaurant tray-delivery robot that fits 55 cm aisles, with tray sensors and a 10.1-inch touchscreen.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=keenon-dinerbot-t8
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/keenon-dinerbot-t8.json
- Category: Indoor delivery
- Locomotion: Wheeled
- Manufacturer: KEENON Robotics (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 468 mm |
| Width | 384 mm |
| Height | 1,111 mm |
| Weight | 34 kg |
| Payload | 20 kg |
| Max speed | 1 m/s (3.6 km/h) |
| Max slope | 5 ° |
| Runtime | 15 h |
| Status | Commercial |
| Sensors | 3x stereo vision sensor |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Availability and where to buy

- Sold in (ISO 3166-1 alpha-2): AE, CN, HK, JP, KR, NL, US
- Maker source: [keenon.com](https://www.keenon.com/about)

Only what the maker's own site states: the countries it names a sales or support channel in, how it takes orders, and the distributors it lists. A country the maker does not name is never filled in.

## Product lineage

- Product family: DINERBOT
- Maker source: [keenon.com](https://www.keenon.com/en/product/T8)

Only the maker's own product family name and the predecessor/successor models the maker's page states are recorded here; a relation the maker does not state is left out. Nothing is scored or ranked.

## Full spec sheet

61 values from 3 documents, checked against maker sources on 2026-11-04.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Variants | T8 LS; T8 LB |  | [cdn-reichelt.de](https://cdn-reichelt.de/documents/datenblatt/A300/EN_FLYER_T8.pdf) |
| Model (manual) | Keenbot T8 (product name FeiYu) | per Keenbot T8 User Manual (2022 edition) | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §3.2 |
| Manual part number | 3.03.02010005-01 | user manual PN | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) |
| Manufacturer address | Building 56, No.1000 Jinhai Road, Pudong District, Shanghai, China |  | [keenon.com](https://www.keenon.com/en/product/T8) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Width | 384 mm |  | [keenon.com](https://www.keenon.com/en/product/T8) |
| Depth | 468 mm |  | [keenon.com](https://www.keenon.com/en/product/T8) |
| Height | 1,111 mm |  | [keenon.com](https://www.keenon.com/en/product/T8) |
| Length | 462 mm | per Keenbot T8 User Manual (2022 edition) (L×W×H 462×384×1096) | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §3.2 |
| Height | 1,096 mm | per Keenbot T8 User Manual (2022 edition) | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §3.2 |
| Weight | 34 kg | T8 LS | [cdn-reichelt.de](https://cdn-reichelt.de/documents/datenblatt/A300/EN_FLYER_T8.pdf) |
| Weight | 38 kg | T8 LB | [cdn-reichelt.de](https://cdn-reichelt.de/documents/datenblatt/A300/EN_FLYER_T8.pdf) |
| Net weight | 35 kg | per Keenbot T8 User Manual (2022 edition); excluding charging pile | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §3.2 |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Max moving speed | 1 m/s |  | [keenon.com](https://www.keenon.com/en/product/T8) |
| Total load capacity | 20 kg |  | [keenon.com](https://www.keenon.com/en/product/T8) |
| Number of layers (default) | 3 |  | [cdn-reichelt.de](https://cdn-reichelt.de/documents/datenblatt/A300/EN_FLYER_T8.pdf) |
| Max capacity per layer | 5 (top two) / 10 (bottom) kg | per Keenbot T8 User Manual (2022 edition) | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §3.2 |
| Chassis | Self-developed 4.0 shock-absorbing chassis |  | [keenon.com](https://www.keenon.com/en/product/T8) |
| Wheels | Drive wheels + driven wheels |  | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §3.1 |

### Terrain & Navigation Limits

| Spec | Value | Note | Source |
|---|---|---|---|
| Minimum passage width | 550 mm |  | [keenon.com](https://www.keenon.com/en/product/T8) |
| Slope angle | 5 ° |  | [keenon.com](https://www.keenon.com/en/product/T8) |
| Obstacle detection (low) | obstacles under 5 cm detected | by 3 stereo vision sensors | [keenon.com](https://www.keenon.com/en/product/T8) |
| Working environment | Dry indoors with flat and smooth ground | per Keenbot T8 User Manual (2022 edition) | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §3.2 |
| Re-mapping requirement | Re-mapping required after significant indoor changes |  | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Battery capacity | DC 25.9 V 20.8 Ah | per Keenbot T8 User Manual (2022 edition) | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §3.2 |
| Battery life | up to 15 h | T8 LS | [cdn-reichelt.de](https://cdn-reichelt.de/documents/datenblatt/A300/EN_FLYER_T8.pdf) |
| Battery life | up to 18 h | T8 LB | [cdn-reichelt.de](https://cdn-reichelt.de/documents/datenblatt/A300/EN_FLYER_T8.pdf) |
| Battery life | 13–16 h | per Keenbot T8 User Manual (2022 edition) | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §3.2 |
| User-replaceable battery | no | battery pack not allowed to be replaced by the user | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charging time | 4.5 h | T8 LS; 15% to 100%, robot powered on | [cdn-reichelt.de](https://cdn-reichelt.de/documents/datenblatt/A300/EN_FLYER_T8.pdf) |
| Charging time | 4 h | T8 LB; 15% to 100% | [cdn-reichelt.de](https://cdn-reichelt.de/documents/datenblatt/A300/EN_FLYER_T8.pdf) |
| Charging time | about 5 h | per Keenbot T8 User Manual (2022 edition) | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §3.2 |
| Charging mode | Auto (charging pile) / manual (adapter) | auto-docks when battery drops to 5% | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §4.1 |
| Charging pile | yes | with location beacon and charging electrodes | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §4.1 |
| Battery charging temperature | 10 to 40 °C |  | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) |

### Environment & Protection

| Spec | Value | Note | Source |
|---|---|---|---|
| Working temperature | 0 to 40 °C |  | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) |
| Working humidity | 5 to 85 % RH |  | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) |
| Storage temperature | −30 to 60 °C |  | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) |
| Storage humidity | 10 to 90 % RH |  | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) |
| Storage altitude | ≤ 1000 m | per Keenbot T8 User Manual (2022 edition) | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §3.2 |
| Brightness | Indoor 300–20000 lux |  | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §3.2 |
| Dust/drip protection | Dust- and drip-proof design, not completely waterproof | no IP code stated | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| Stereo vision sensors | 3 | detect common high obstacles and those under 5 cm | [keenon.com](https://www.keenon.com/en/product/T8) |
| LiDAR | LiDAR |  | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §3.1 |
| RGB-D camera | RGB-D camera |  | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) |
| Image module | Top image module (camera) |  | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §3.1 |
| Tray sensors | Tray detection sensors | not available on T8 LB | [cdn-reichelt.de](https://cdn-reichelt.de/documents/datenblatt/A300/EN_FLYER_T8.pdf) |
| Microphone | yes |  | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §3.1 |
| Anti-collision strip | yes |  | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §3.1 |

### Payload & Mounting

| Spec | Value | Note | Source |
|---|---|---|---|
| Layer size, upper two layers | 383 × 342 mm |  | [cdn-reichelt.de](https://cdn-reichelt.de/documents/datenblatt/A300/EN_FLYER_T8.pdf) |
| Layer size, bottom layer | 325 × 318 mm |  | [cdn-reichelt.de](https://cdn-reichelt.de/documents/datenblatt/A300/EN_FLYER_T8.pdf) |
| Open tray angle | 300 ° |  | [keenon.com](https://www.keenon.com/en/product/T8) |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Emergency stop | Stop button |  | [cdn-reichelt.de](https://cdn-reichelt.de/documents/datenblatt/A300/EN_FLYER_T8.pdf) |
| Obstacle avoidance | 3D perception, 3 stereo vision sensors |  | [keenon.com](https://www.keenon.com/en/product/T8) |

### Controls & Operation

| Spec | Value | Note | Source |
|---|---|---|---|
| Modes | Delivery; Snack Delivery; Multi-Destination; Direct Delivery; Birthday |  | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §4.4 |
| Max tables per trip | 20 | Multi-Destination mode | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §4.4 |
| Multi-robot collaboration | yes | patented multi-robot dispatching | [cdn-reichelt.de](https://cdn-reichelt.de/documents/datenblatt/A300/EN_FLYER_T8.pdf) |
| Remote calling / app tracking | yes |  | [keenon.com](https://www.keenon.com/en/product/T8) |

### Audio, Lights & HMI

| Spec | Value | Note | Source |
|---|---|---|---|
| Operation screen | 10.1-inch touch screen |  | [cdn-reichelt.de](https://cdn-reichelt.de/documents/datenblatt/A300/EN_FLYER_T8.pdf) |
| Speaker | yes | voice guidance | [store.todsystem.com](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf) · §3.1 |
| Tray indicators | yes |  | [cdn-reichelt.de](https://cdn-reichelt.de/documents/datenblatt/A300/EN_FLYER_T8.pdf) |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Accessories | Charging pile; floating tray; call button system; call button; call button system bridge; notification bell; robot access control module; air box |  | [keenon.com](https://www.keenon.com/en/product/T8) |

## Documents

- [DINERBOT T8 product page (KEENON)](https://www.keenon.com/en/product/T8)
- [DINERBOT T8 flyer (KEENON, via reichelt)](https://cdn-reichelt.de/documents/datenblatt/A300/EN_FLYER_T8.pdf)
- [Keenbot T8 User Manual (Keenon, 2022, via TOD System)](https://store.todsystem.com/wp-content/uploads/2024/10/Guide-dutilisation-Dinnerbot-T8-1.pdf)

## Sources

- Official page: [keenon.com](https://www.keenon.com/en/product/T8)
- [keenon.com](https://www.keenon.com/about)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-25). Source repository: https://github.com/htcrefactor/robot-catalog*
