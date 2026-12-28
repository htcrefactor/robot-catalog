# Pudu Robotics BellaBot

> Cat-faced restaurant and retail tray-delivery robot with four trays (10 kg each), dual LiDAR/visual SLAM and swappable battery.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=pudu-bellabot
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/pudu-bellabot.json
- Wikidata: [Q126038574](https://www.wikidata.org/wiki/Q126038574)
- Category: Indoor delivery
- Locomotion: Wheeled
- Manufacturer: Pudu Robotics (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 565 mm |
| Width | 537 mm |
| Height | 1,290 mm |
| Weight | 55 kg |
| Payload | 40 kg |
| Max speed | 1.2 m/s (4.3 km/h) |
| Min speed | 0.5 m/s |
| Max slope | 5 ° |
| Max step height | 10 mm |
| Runtime | 13 h |
| Status | Commercial |
| Sensors | LiDAR, 3x RGBD camera, Visual SLAM camera, Infrared tray sensors |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Availability and where to buy

- Sold in (ISO 3166-1 alpha-2): CN, HK, JP, KR, NL, SG, US
- Maker source: [cdn.pudutech.com](https://cdn.pudutech.com/Pudu_Robotics_Product_Brochure_V1_2_20250414_EN_998195fd54.pdf)

Only what the maker's own site states: the countries it names a sales or support channel in, how it takes orders, and the distributors it lists. A country the maker does not name is never filled in.

## Battery and charging

- Swappable battery: yes
- Full charge time: 270 min

Only battery and charging values the maker states are recorded here. Capacity is in Wh, full charge time in minutes (upper bound of a stated range), and a value the maker does not state is left out rather than estimated. Nothing is scored or ranked.

## Product lineage

- Product family: BellaBot
- Maker source: [pudurobotics.com](https://www.pudurobotics.com/en/products/bellabot)

Only the maker's own product family name and the predecessor/successor models the maker's page states are recorded here; a relation the maker does not state is left out. Nothing is scored or ranked.

## Support & warranty

- Warranty period: 1-year warranty for free (warranty periods may vary by component)
- Warranty scope: Free warranty service from the date of product sale for quality issues during the warranty period; inspection, labour, replacement parts, test fees and courier charges are covered (warranty periods differ by component)
- Service model: After-sales service hotline; remote technical support and on-site service when necessary; 24-hour speed maintenance
- Software support policy: Remote upgrade for free
- Spare parts availability: Free replacement parts during the warranty period; after it, parts and repair are charged at standard prices
- Maker source: [pudurobotics.com](https://www.pudurobotics.com/uk/support)

Only what the maker states on its own page or document is recorded here: warranty period, what the warranty covers, service model, software-support policy and spare-part availability. A value the maker does not state is left out, and nothing is scored or ranked.

## Full spec sheet

56 values from 2 documents, checked against maker sources on 2026-11-04.

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Length | 565 mm |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Width | 537 mm |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Height | 1,290 mm |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Robot weight | 55 kg |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Machine material | ABS / aviation-grade aluminum alloy |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Max load capacity | 40 kg | 10 kg per tray | [pudurobotics.com](https://www.pudurobotics.com/en/products/bellabot) |
| Number of trays | 4 |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Load per tray | 10 kg |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Max cruise speed | 1.2 m/s | adjustable | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Min cruise speed | 0.5 m/s | adjustable | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Suspension | Automotive-grade adaptive variable independent suspension |  | [pudurobotics.com](https://www.pudurobotics.com/en/products/bellabot) |

### Terrain & Navigation Limits

| Spec | Value | Note | Source |
|---|---|---|---|
| Min. travel width | 700 mm |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Min. turning width | 650 mm | latest APK version required | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Max. surmountable height | 10 mm |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Max. climbing angle | 5 ° |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Navigation | Laser and visual integrated SLAM positioning |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Positioning method (marker) | Marker positioning, max ceiling height 8 m | optional high-level code | [pudurobotics.com](https://www.pudurobotics.com/en/products/bellabot) |
| Positioning method (laser) | Laser positioning, code-free, no height restriction |  | [pudurobotics.com](https://www.pudurobotics.com/en/products/bellabot) |
| Surface requirement | Indoor environment, flat and smooth ground |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Operating voltage | 23–29.4 V DC |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Battery capacity | 25.6 Ah |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Battery life | 12–24 h | academy spec table | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Battery life | 13 h | no load (product page) | [pudurobotics.com](https://www.pudurobotics.com/en/products/bellabot) |
| Swappable battery | yes | quick battery swap | [pudurobotics.com](https://www.pudurobotics.com/en/products/bellabot) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charger power input | AC 100–240 V, 50/60 Hz |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Charger power output | 29.4 V, 8 A |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Charging time | 4.5 h |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |

### Environment & Protection

| Spec | Value | Note | Source |
|---|---|---|---|
| Working temperature | 0 to 40 °C |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Working humidity | ≤ 85 % RH |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Storage temperature | −40 to 65 °C | RH ≤ 85% | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Working altitude | < 2000 m |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| IP rating | IP20 |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| LiDAR | LiDAR (laser SLAM) |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| RGBD cameras | 3 | 3D omnidirectional obstacle avoidance | [pudurobotics.com](https://www.pudurobotics.com/en/products/bellabot) |
| Vision sensor | Visual SLAM vision sensor |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Tray sensors | Infrared tray sensors |  | [pudurobotics.com](https://www.pudurobotics.com/en/products/bellabot) |
| Touch sensor | Touch sensor on head (haptic feedback) |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Microphone | 6-mic circular array kit |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| Operating system | Android |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Management app | PUDU Link app (call, monitor, configure, view operational data) |  | [pudurobotics.com](https://www.pudurobotics.com/en/products/bellabot) |

### Payload & Mounting

| Spec | Value | Note | Source |
|---|---|---|---|
| Tray dimensions | 410 × 510 mm | Product page states 41.00 × 50.01 cm | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Height between trays | 230 / 200 / 200 / 180 mm | top to bottom | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Obstacle avoidance | 3D omnidirectional; stops for obstacles at any angle, low-lying and overhanging |  | [pudurobotics.com](https://www.pudurobotics.com/en/products/bellabot) |
| Obstacle stop response time | 0.5 s | as short as | [pudurobotics.com](https://www.pudurobotics.com/en/products/bellabot) |
| Emergency stop | Emergency switch |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |

### Controls & Operation

| Spec | Value | Note | Source |
|---|---|---|---|
| Operating modes | Delivery; Cruise; Direct; Birthday; Escorting |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Calling methods | PUDU Link app; push-button caller; 4G watch |  | [pudurobotics.com](https://www.pudurobotics.com/en/products/bellabot) |

### Audio, Lights & HMI

| Spec | Value | Note | Source |
|---|---|---|---|
| Screen | 10.1-inch LCD | animated cat-face expressions | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Speakers | 2 × 10 W stereo |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |
| Light interaction | Light strip; status-dependent light effects |  | [pudurobotics.com](https://www.pudurobotics.com/en/products/bellabot) |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Service life | 5 years |  | [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao) |

### Support & warranty

| Spec | Value | Note | Source |
|---|---|---|---|
| Warranty period | 1-year warranty for free (warranty periods may vary by component) | Pudu support page (UK): 1-year warranty for free; warranty periods differ by component | [pudurobotics.com](https://www.pudurobotics.com/uk/support) |
| Warranty scope | Free warranty service from the date of product sale for quality issues during the warranty period; inspection, labour, replacement parts, test fees and courier charges are covered (warranty periods differ by component) |  | [pudurobotics.com](https://www.pudurobotics.com/uk/support) |
| Service model | After-sales service hotline; remote technical support and on-site service when necessary; 24-hour speed maintenance |  | [pudurobotics.com](https://www.pudurobotics.com/uk/support) |
| Software support policy | Remote upgrade for free |  | [pudurobotics.com](https://www.pudurobotics.com/uk/support) |
| Spare parts availability | Free replacement parts during the warranty period; after it, parts and repair are charged at standard prices |  | [pudurobotics.com](https://www.pudurobotics.com/uk/support) |

## Documents

- [BellaBot product page (Pudu Robotics)](https://www.pudurobotics.com/en/products/bellabot)
- [BellaBot Product Introduction (PUDU Academy)](https://academy.pudutech.com/en/docs/chan-pin-jie-shao)

## Sources

- Official page: [pudurobotics.com](https://www.pudurobotics.com/en/products/bellabot)
- [pudurobotics.com](https://www.pudurobotics.com/products/bellabot)
- [academy.pudutech.com](https://academy.pudutech.com/en/docs/chan-pin-jie-shao)
- [cdn.pudutech.com](https://cdn.pudutech.com/Pudu_Robotics_Product_Brochure_V1_2_20250414_EN_998195fd54.pdf)
- [pudurobotics.com](https://www.pudurobotics.com/uk/support)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-29). Source repository: https://github.com/htcrefactor/robot-catalog*
