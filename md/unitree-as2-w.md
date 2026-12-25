# Unitree Robotics As2-W

> Compact wheel-legged quadruped with 7-inch wheels, side-follow mode and SDK/APIs for security, inspection and outdoor carrying; 0–3.7 m/s normal, ~6 m/s max.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=unitree-as2-w
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/unitree-as2-w.json
- Category: Wheel-legged
- Locomotion: Wheel-legged
- Manufacturer: Unitree Robotics (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 721 mm |
| Width | 493 mm |
| Height | 521 mm |
| Weight | 25 kg |
| Payload | 16 kg |
| Max speed | 6 m/s (21.6 km/h) |
| Wheel diameter | 178 mm |
| Wheels | 4 |
| Degrees of freedom | 16 |
| Max slope | 45 ° |
| Max step height | 400 mm |
| Stairs | yes |
| Max stair riser | 300 mm |
| Runtime | 3 h |
| Battery | 648 Wh |
| IP rating | IP54 |
| Status | Commercial |
| Price | Contact sales |
| API | yes |
| SDK | yes |
| Simulation models | URDF |
| Compute | 8-core high-performance CPU; optional high-compute expansion dock (e.g. Orin NX, 150 TOPS module) |
| Sensors | 64–128-line LiDAR, HD camera, GPS, Microphone |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Battery and charging

- Battery capacity (maker-stated): 648 Wh
- Battery chemistry: Li-ion
- Dock type: charging dock

Only battery and charging values the maker states are recorded here. Capacity is in Wh, full charge time in minutes (upper bound of a stated range), and a value the maker does not state is left out rather than estimated. Nothing is scored or ranked.

## Official downloads

- urdf · en — [As2-W URDF (unitree_ros)](https://github.com/unitreerobotics/unitree_ros/blob/master/robots/as2w_description/as2w.urdf)

Only documents the maker publishes on its own site, documentation site or repository are listed here. A mirror, reseller or community copy is never linked, and a robot whose maker publishes none has no list rather than a guessed link.

## Product lineage

- Product family: As2
- Maker source: [unitree.com](https://www.unitree.com/As2-W)

Only the maker's own product family name and the predecessor/successor models the maker's page states are recorded here; a relation the maker does not state is left out. Nothing is scored or ranked.

## Support & warranty

- Warranty period: 12 months
- Warranty scope: Defects under normal use; excludes misuse, unauthorised modification or disassembly, non-original parts, water or dust ingress, falls and developer-mode programs (Unitree after-sales terms)
- Service model: Ship-in after-sales service: send the product to Unitree, which tests it and repairs or replaces parts; online repair requests via the Unitree service console
- Maker source: [unitree.com](https://www.unitree.com/As2-W)

Only what the maker states on its own page or document is recorded here: warranty period, what the warranty covers, service model, software-support policy and spare-part availability. A value the maker does not state is left out, and nothing is scored or ranked.

## Full spec sheet

60 values from 1 document, checked against maker sources on 2026-11-04.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Variants | As2-W X; As2-W EDU (custom industry solutions) |  | [unitree.com](https://www.unitree.com/As2-W) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Length | 721 mm | standing | [unitree.com](https://www.unitree.com/As2-W) |
| Width | 493 mm | standing | [unitree.com](https://www.unitree.com/As2-W) |
| Height (standing) | 521 mm |  | [unitree.com](https://www.unitree.com/As2-W) |
| Length | 768 mm | lying prone | [unitree.com](https://www.unitree.com/As2-W) |
| Width | 602 mm | lying prone | [unitree.com](https://www.unitree.com/As2-W) |
| Height (lying prone) | 211 mm |  | [unitree.com](https://www.unitree.com/As2-W) |
| Tyre size | 178 mm | 7 inch; radius 50 mm as stated | [unitree.com](https://www.unitree.com/As2-W) |
| Material | Aluminium alloy + high-strength engineering plastic |  | [unitree.com](https://www.unitree.com/As2-W) |
| Weight (with battery) | 25 kg | approx. | [unitree.com](https://www.unitree.com/As2-W) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Degrees of freedom (joint motors) | 16 |  | [unitree.com](https://www.unitree.com/As2-W) |
| Max standing load | 150 kg | approx., static | [unitree.com](https://www.unitree.com/As2-W) |
| Continuous walking load | 16 kg | approx. | [unitree.com](https://www.unitree.com/As2-W) |
| Speed (normal) | 0–3.7 m/s |  | [unitree.com](https://www.unitree.com/As2-W) |
| Max speed | 6 m/s | approx.; 'over 6 m/s' in headline | [unitree.com](https://www.unitree.com/As2-W) |

### Terrain & Navigation Limits

| Spec | Value | Note | Source |
|---|---|---|---|
| Slope walking capability | 45 ° | approx. | [unitree.com](https://www.unitree.com/As2-W) |
| Stair climbing | 30 cm |  | [unitree.com](https://www.unitree.com/As2-W) |
| Max climb height | 0.4–0.8 m | approx.; 80 cm steps | [unitree.com](https://www.unitree.com/As2-W) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Supply voltage | 36–50.4 V |  | [unitree.com](https://www.unitree.com/As2-W) |
| Power supply | Lithium battery |  | [unitree.com](https://www.unitree.com/As2-W) |
| Battery capacity | 648 Wh | 15,000 mAh | [unitree.com](https://www.unitree.com/As2-W) |
| Battery life (unloaded) | 3 h | ~3 h continuous walking, approx. 30 km (headline: 3 h+, >33 km) | [unitree.com](https://www.unitree.com/As2-W) |
| Range (unloaded) | 30 km | approx. | [unitree.com](https://www.unitree.com/As2-W) |
| Battery life (16 kg load) | >2 h | approx. 25 km (headline: >16 km) | [unitree.com](https://www.unitree.com/As2-W) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charger | 50.4 V 7.4 A fast charging |  | [unitree.com](https://www.unitree.com/As2-W) |
| Charging dock | EDU only |  | [unitree.com](https://www.unitree.com/As2-W) |

### Environment & Protection

| Spec | Value | Note | Source |
|---|---|---|---|
| Operating temperature | −20 to 55 °C |  | [unitree.com](https://www.unitree.com/As2-W) |
| Protection rating | IP54 |  | [unitree.com](https://www.unitree.com/As2-W) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| Microphone | Yes |  | [unitree.com](https://www.unitree.com/As2-W) |
| GPS | Yes | disabled by default; enabled with user authorization; mainland China version only (footnote [4]) | [unitree.com](https://www.unitree.com/As2-W) |
| Camera | HD camera |  | [unitree.com](https://www.unitree.com/As2-W) |
| LiDAR | Industrial-grade 64–128-line ultra-wide-angle LiDAR |  | [unitree.com](https://www.unitree.com/As2-W) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| Computing power | 8-core high-performance CPU |  | [unitree.com](https://www.unitree.com/As2-W) |
| Expansion module compute | 150 TOPS | optional high-performance expansion module | [unitree.com](https://www.unitree.com/As2-W) |
| High computing power expansion dock | Multiple brands/models, e.g. NVIDIA Orin NX | EDU only | [unitree.com](https://www.unitree.com/As2-W) |
| Secondary development | Supported; SDK and APIs support large AI models |  | [unitree.com](https://www.unitree.com/As2-W) |
| UniStore platform | Supported |  | [unitree.com](https://www.unitree.com/As2-W) |
| Smart OTA upgrade | Continuous upgrades |  | [unitree.com](https://www.unitree.com/As2-W) |

### Connectivity & Interfaces

| Spec | Value | Note | Source |
|---|---|---|---|
| Wi-Fi | Wi-Fi 6 |  | [unitree.com](https://www.unitree.com/As2-W) |
| Bluetooth | 5.2 |  | [unitree.com](https://www.unitree.com/As2-W) |
| 4G | Yes | disabled by default; enabled with user authorization | [unitree.com](https://www.unitree.com/As2-W) |
| Gigabit Ethernet | 1 port |  | [unitree.com](https://www.unitree.com/As2-W) |
| SBUS | 1 port |  | [unitree.com](https://www.unitree.com/As2-W) |

### Payload & Mounting

| Spec | Value | Note | Source |
|---|---|---|---|
| Power output | BAT |  | [unitree.com](https://www.unitree.com/As2-W) |

### Actuation & Joints

| Spec | Value | Note | Source |
|---|---|---|---|
| Joint bearings | Industrial-grade crossed roller bearings |  | [unitree.com](https://www.unitree.com/As2-W) |
| Joint motors | Low-inertia, high-speed inner-rotor PMSM |  | [unitree.com](https://www.unitree.com/As2-W) |
| Max joint torque | 95 N·m | approx.; industrial-grade joint modules | [unitree.com](https://www.unitree.com/As2-W) |
| Range of motion (body) | −45 to 45 ° |  | [unitree.com](https://www.unitree.com/As2-W) |
| Range of motion (thigh) | −115 to 200 ° |  | [unitree.com](https://www.unitree.com/As2-W) |
| Range of motion (shank) | −159 to −47 ° |  | [unitree.com](https://www.unitree.com/As2-W) |
| Joint encoder | Dual encoders |  | [unitree.com](https://www.unitree.com/As2-W) |
| Cooling system | Local air cooling |  | [unitree.com](https://www.unitree.com/As2-W) |

### Controls & Operation

| Spec | Value | Note | Source |
|---|---|---|---|
| Side-follow system | ISS 3.0 Intelligent Side-follow System (centimetre-level positioning) |  | [unitree.com](https://www.unitree.com/As2-W) |
| Remote controller | Included |  | [unitree.com](https://www.unitree.com/As2-W) |

### Audio, Lights & HMI

| Spec | Value | Note | Source |
|---|---|---|---|
| Speaker | Yes |  | [unitree.com](https://www.unitree.com/As2-W) |
| Front light | Yes |  | [unitree.com](https://www.unitree.com/As2-W) |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Price | Contact sales | tax and freight excluded | [unitree.com](https://www.unitree.com/As2-W) |

### Support & warranty

| Spec | Value | Note | Source |
|---|---|---|---|
| Warranty period | 12 months |  | [unitree.com](https://www.unitree.com/As2-W) |
| Warranty scope | Defects under normal use; excludes misuse, unauthorised modification or disassembly, non-original parts, water or dust ingress, falls and developer-mode programs (Unitree after-sales terms) |  | [unitree.com](https://www.unitree.com/terms/) |
| Service model | Ship-in after-sales service: send the product to Unitree, which tests it and repairs or replaces parts; online repair requests via the Unitree service console |  | [unitree.com](https://www.unitree.com/terms/) |

## Documents

- [Unitree As2-W product page (As2-W X / EDU parameter table)](https://www.unitree.com/As2-W)

## Notes

Unitree As2-W page (checked 2026-11-17): 721 x 493 x 521 mm, about 25 kg with battery, 7-inch wheels (178 mm), 16 joint motors, 95 N.m peak joint torque, 648 Wh (15000 mAh) battery, 0-3.7 m/s (max ~6 m/s), about 3 h unloaded / >2 h with 16 kg, IP54, 64-128-line LiDAR, 36-50.4 V supply. The 150 TOPS figure in the summary is the optional expansion module, not standard compute. Terrain (issue #166): maximum climb height stated as 0.4–0.8 m, kept at the lower bound.

## Sources

- Official page: [unitree.com](https://www.unitree.com/As2-W)
- [github.com](https://github.com/unitreerobotics/unitree_ros/blob/master/robots/as2w_description/as2w.urdf)
- [younginmobility.com](https://www.younginmobility.com/)
- [unitree.com](https://www.unitree.com/terms/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-26). Source repository: https://github.com/htcrefactor/robot-catalog*
