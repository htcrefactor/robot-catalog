# Unitree Robotics Go2-W

> Consumer/education wheel-legged version of Go2 with 7-inch pneumatic in-wheel-motor tyres; runtime stated 1.5–3 h (lower bound recorded), payload ≈8 kg (max ~12 kg).

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=unitree-go2-w
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/unitree-go2-w.json
- Category: Wheel-legged
- Locomotion: Wheel-legged
- Manufacturer: Unitree Robotics (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 700 mm |
| Width | 430 mm |
| Height | 500 mm |
| Weight | 18 kg |
| Payload | 8 kg |
| Max speed | 2.5 m/s (9.0 km/h) |
| Wheel diameter | 178 mm |
| Wheels | 4 |
| Degrees of freedom | 16 |
| Max slope | 35 ° |
| Max step height | 700 mm |
| Runtime | 1.5 h |
| Status | Commercial |
| API | yes |
| SDK | yes |
| SDK languages | C++, Python |
| Simulation models | URDF, MJCF |
| API access | open |
| Compute | 8-core high-performance CPU; optional expansion module (e.g. Orin NX) |
| Sensors | Super-wide-angle 3D LiDAR, HD wide-angle camera |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Official downloads

- urdf · en — [Go2-W URDF (unitree_ros)](https://github.com/unitreerobotics/unitree_ros/blob/master/robots/go2w_description/urdf/go2w_description.urdf)
- mjcf · en — [Go2-W MJCF model (unitree_mujoco)](https://github.com/unitreerobotics/unitree_mujoco/blob/main/unitree_robots/go2w/go2w.xml)
- sdk · en — [unitree_sdk2 (C++/Python SDK)](https://github.com/unitreerobotics/unitree_sdk2)

Only documents the maker publishes on its own site, documentation site or repository are listed here. A mirror, reseller or community copy is never linked, and a robot whose maker publishes none has no list rather than a guessed link.

## Support & warranty

- Warranty period: 12 months
- Warranty scope: Defects under normal use; excludes misuse, unauthorised modification or disassembly, non-original parts, water or dust ingress, falls and developer-mode programs (Unitree after-sales terms)
- Service model: Ship-in after-sales service: send the product to Unitree, which tests it and repairs or replaces parts; online repair requests via the Unitree service console
- Maker source: [unitree.com](https://www.unitree.com/go2-w)

Only what the maker states on its own page or document is recorded here: warranty period, what the warranty covers, service model, software-support policy and spare-part availability. A value the maker does not state is left out, and nothing is scored or ranked.

## Full spec sheet

36 values from 1 document, checked against maker sources on 2026-11-04.

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Length | 70 cm | standing | [unitree.com](https://www.unitree.com/go2-w) |
| Width | 43 cm | standing | [unitree.com](https://www.unitree.com/go2-w) |
| Height (standing) | 50 cm |  | [unitree.com](https://www.unitree.com/go2-w) |
| Weight (with battery) | 18 kg | about | [unitree.com](https://www.unitree.com/go2-w) |
| Tyres | 7-inch pneumatic tire with in-wheel motor |  | [unitree.com](https://www.unitree.com/go2-w) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Payload | 8 kg | ≈8 kg | [unitree.com](https://www.unitree.com/go2-w) |
| Maximum payload | 12 kg | MAX ~12 kg | [unitree.com](https://www.unitree.com/go2-w) |
| Speed | 0–2.5 m/s |  | [unitree.com](https://www.unitree.com/go2-w) |
| Degrees of freedom | 16 |  | [unitree.com](https://www.unitree.com/go2-w) |

### Terrain & Navigation Limits

| Spec | Value | Note | Source |
|---|---|---|---|
| Max climb/drop height | <70 cm |  | [unitree.com](https://www.unitree.com/go2-w) |
| Max climb angle | 35 ° |  | [unitree.com](https://www.unitree.com/go2-w) |
| Obstacle crossing | 70 cm | 'Conquest 70cm, Overcome Obstacles' | [unitree.com](https://www.unitree.com/go2-w) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Voltage | 33.6 V |  | [unitree.com](https://www.unitree.com/go2-w) |
| Battery | 15,000 mAh | long-endurance battery | [unitree.com](https://www.unitree.com/go2-w) |
| Endurance | 1.5–3 h |  | [unitree.com](https://www.unitree.com/go2-w) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charger | 33.6 V 9 A fast charge |  | [unitree.com](https://www.unitree.com/go2-w) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| LiDAR | Super-wide-angle 3D LiDAR |  | [unitree.com](https://www.unitree.com/go2-w) |
| Camera | HD wide-angle camera |  | [unitree.com](https://www.unitree.com/go2-w) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| Basic computing power | 8-core high-performance CPU |  | [unitree.com](https://www.unitree.com/go2-w) |
| OTA updates | Upgraded intelligent OTA |  | [unitree.com](https://www.unitree.com/go2-w) |
| Secondary development | Supported | see secondary development manual | [unitree.com](https://www.unitree.com/go2-w) |
| Expansion module | Multiple brands and models available, such as NVIDIA Orin NX | accessory | [unitree.com](https://www.unitree.com/go2-w) |

### Connectivity & Interfaces

| Spec | Value | Note | Source |
|---|---|---|---|
| Wi-Fi | Wi-Fi 6 |  | [unitree.com](https://www.unitree.com/go2-w) |
| Cellular | 4G |  | [unitree.com](https://www.unitree.com/go2-w) |
| Bluetooth | Yes |  | [unitree.com](https://www.unitree.com/go2-w) |

### Actuation & Joints

| Spec | Value | Note | Source |
|---|---|---|---|
| Joint motors | 16 | aluminium knee joint motors | [unitree.com](https://www.unitree.com/go2-w) |
| Max joint torque | 45 N·m | about; maximum torque of the largest joint motor, varies across the 16 joint motors | [unitree.com](https://www.unitree.com/go2-w) |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Intended use | Civilian robot; dangerous modifications or hazardous use prohibited |  | [unitree.com](https://www.unitree.com/go2-w) |

### Controls & Operation

| Spec | Value | Note | Source |
|---|---|---|---|
| Basic actions | Supported |  | [unitree.com](https://www.unitree.com/go2-w) |
| App support | Yes |  | [unitree.com](https://www.unitree.com/go2-w) |
| Manual controller | Included |  | [unitree.com](https://www.unitree.com/go2-w) |

### Audio, Lights & HMI

| Spec | Value | Note | Source |
|---|---|---|---|
| Front lighting lamp | Yes |  | [unitree.com](https://www.unitree.com/go2-w) |
| Voice function | Yes |  | [unitree.com](https://www.unitree.com/go2-w) |

### Support & warranty

| Spec | Value | Note | Source |
|---|---|---|---|
| Warranty period | 12 months |  | [unitree.com](https://www.unitree.com/go2-w) |
| Warranty scope | Defects under normal use; excludes misuse, unauthorised modification or disassembly, non-original parts, water or dust ingress, falls and developer-mode programs (Unitree after-sales terms) |  | [unitree.com](https://www.unitree.com/terms/) |
| Service model | Ship-in after-sales service: send the product to Unitree, which tests it and repairs or replaces parts; online repair requests via the Unitree service console |  | [unitree.com](https://www.unitree.com/terms/) |

## Documents

- [Unitree Go2-W product page (parameter details)](https://www.unitree.com/go2-w)

## Notes

Unitree Go2-W page (checked 2026-11-17): 70 x 43 x 50 cm, about 18 kg, 16 joint motors, payload about 8 kg (max ~12 kg), 0-2.5 m/s, 35 deg climb, 15000 mAh battery with 1.5-3 h endurance (1.5 h recorded is the lower bound), 7-inch pneumatic tyres (178 mm). Terrain (issue #166): maximum climb drop height stated as under 70 cm.

## Sources

- Official page: [unitree.com](https://www.unitree.com/go2-w)
- [github.com](https://github.com/unitreerobotics/unitree_sdk2)
- [github.com](https://github.com/unitreerobotics/unitree_ros/blob/master/robots/go2w_description/urdf/go2w_description.urdf)
- [github.com](https://github.com/unitreerobotics/unitree_sdk2_python)
- [github.com](https://github.com/unitreerobotics/unitree_ros)
- [github.com](https://github.com/unitreerobotics/unitree_ros2)
- [github.com](https://github.com/unitreerobotics/unitree_mujoco)
- [younginmobility.com](https://www.younginmobility.com/)
- [github.com](https://github.com/unitreerobotics/unitree_mujoco/blob/main/unitree_robots/go2w/go2w.xml)
- [unitree.com](https://www.unitree.com/terms/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-26). Source repository: https://github.com/htcrefactor/robot-catalog*
