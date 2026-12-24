# Unitree Robotics B2

> Heavy industrial quadruped for power inspection, emergency rescue and logistics with 40 kg walking load.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=unitree-b2
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/unitree-b2.json
- Category: Quadruped
- Locomotion: Legged
- Manufacturer: Unitree Robotics (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 1,098 mm |
| Width | 450 mm |
| Height | 645 mm |
| Weight | 60 kg |
| Payload | 40 kg |
| Max speed | 6 m/s (21.6 km/h) |
| Max slope | 45 ° |
| Max step height | 400 mm |
| Stairs | yes |
| Max stair riser | 200 mm |
| Runtime | 4 h |
| Battery | 2,250 Wh |
| IP rating | IP67 |
| Status | Commercial |
| API | yes |
| ROS | yes |
| ROS 2 | yes |
| ROS distributions | foxy, humble |
| SDK languages | C++, Python |
| Simulation models | URDF, MJCF, USD |
| API access | open |
| On-board compute | yes |
| Compute | Intel Core i5 (platform) + Intel Core i7 (user development); optional i7 or Orin NX (up to 3 devices) |
| Sensors | 3D LiDAR, Depth camera ×2, Optical camera ×2 |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Battery and charging

- Battery capacity (maker-stated): 2,250 Wh
- Swappable battery: yes
- Auto-dock: yes
- Dock type: charging dock

Only battery and charging values the maker states are recorded here. Capacity is in Wh, full charge time in minutes (upper bound of a stated range), and a value the maker does not state is left out rather than estimated. Nothing is scored or ranked.

## Official downloads

- urdf · en — [B2 URDF (unitree_ros)](https://github.com/unitreerobotics/unitree_ros/blob/master/robots/b2_description/urdf/b2_description.urdf)
- mjcf · en — [B2 MJCF model (unitree_mujoco)](https://github.com/unitreerobotics/unitree_mujoco/blob/main/unitree_robots/b2/b2.xml)
- sdk · en — [unitree_sdk2 (C++/Python SDK)](https://github.com/unitreerobotics/unitree_sdk2)
- other · en — [B2 USD asset (unitree_model)](https://github.com/unitreerobotics/unitree_model/blob/main/B2/usd/B2.usd)

Only documents the maker publishes on its own site, documentation site or repository are listed here. A mirror, reseller or community copy is never linked, and a robot whose maker publishes none has no list rather than a guessed link.

## Product lineage

- Product family: B2
- Maker source: [unitree.com](https://www.unitree.com/b2)

Only the maker's own product family name and the predecessor/successor models the maker's page states are recorded here; a relation the maker does not state is left out. Nothing is scored or ranked.

## Full spec sheet

42 values from 1 document, checked against maker sources on 2026-11-04.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Manufacturer | Unitree Robotics (Hangzhou Yushu Technology Co., Ltd.) |  | [unitree.com](https://www.unitree.com/b2) |
| Robot type | Industrial-grade quadruped robot |  | [unitree.com](https://www.unitree.com/b2) |
| Variants | B2 (legged); wheeled-foot form optional | "Innovative structural design realizes switching between legged and wheeled forms (optional)" | [unitree.com](https://www.unitree.com/b2) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Length (standing) | 1,098 mm | ≈ 1098 × 450 × 645 mm | [unitree.com](https://www.unitree.com/b2) |
| Width (standing) | 450 mm | approx. | [unitree.com](https://www.unitree.com/b2) |
| Height (standing) | 645 mm | approx. | [unitree.com](https://www.unitree.com/b2) |
| Length (lying prone) | 880 mm | ≈ 880 × 460 × 330 mm | [unitree.com](https://www.unitree.com/b2) |
| Width (lying prone) | 460 mm | approx. | [unitree.com](https://www.unitree.com/b2) |
| Height (lying prone) | 330 mm | approx. | [unitree.com](https://www.unitree.com/b2) |
| Weight (with battery) | 60 kg | ≈ 60 kg total weight, battery included | [unitree.com](https://www.unitree.com/b2) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Load (standing) | ≥ 120 kg | standing load | [unitree.com](https://www.unitree.com/b2) |
| Load (walking) | > 40 kg | continuous walking load | [unitree.com](https://www.unitree.com/b2) |
| Running speed | > 6 m/s | realized in special configurations; in practice there is a speed limit for security purposes | [unitree.com](https://www.unitree.com/b2) |
| Max jump distance | > 1.6 m |  | [unitree.com](https://www.unitree.com/b2) |

### Terrain & Navigation Limits

| Spec | Value | Note | Source |
|---|---|---|---|
| Ditch jumping width | 0.5–1.2 m |  | [unitree.com](https://www.unitree.com/b2) |
| Continuous stair climbing | 20–25 cm | stairs of 20–25 cm | [unitree.com](https://www.unitree.com/b2) |
| Climbing ability | 40 cm | climb up and down stairs of 40 cm in forward direction; obstacle crossing max 40 cm | [unitree.com](https://www.unitree.com/b2) |
| Climbing angle | > 45 ° |  | [unitree.com](https://www.unitree.com/b2) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Battery capacity | 45 Ah |  | [unitree.com](https://www.unitree.com/b2) |
| Battery energy | 2,250 Wh |  | [unitree.com](https://www.unitree.com/b2) |
| Battery voltage | 58 V |  | [unitree.com](https://www.unitree.com/b2) |
| Battery quick change | yes | plug-in battery supports quick change | [unitree.com](https://www.unitree.com/b2) |
| Battery life | 4–6 h |  | [unitree.com](https://www.unitree.com/b2) |
| Continuous walking without load | > 5 h | mileage > 20 km | [unitree.com](https://www.unitree.com/b2) |
| Continuous walking with 20 kg load | > 4 h | mileage > 15 km | [unitree.com](https://www.unitree.com/b2) |
| Range per charge (no load) | > 20 km |  | [unitree.com](https://www.unitree.com/b2) |
| Range per charge (20 kg load) | > 15 km |  | [unitree.com](https://www.unitree.com/b2) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Autonomous charging | Optional | supports autonomous charging solutions (optional) | [unitree.com](https://www.unitree.com/b2) |

### Environment & Protection

| Spec | Value | Note | Source |
|---|---|---|---|
| Operating temperature | −20 to 55 °C |  | [unitree.com](https://www.unitree.com/b2) |
| Ingress protection | IP67 |  | [unitree.com](https://www.unitree.com/b2) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| 3D LiDAR | 1 | varies with configuration | [unitree.com](https://www.unitree.com/b2) |
| Depth cameras | 2 | varies with configuration | [unitree.com](https://www.unitree.com/b2) |
| Optical cameras | 2 | varies with configuration | [unitree.com](https://www.unitree.com/b2) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| Computer (platform functions) | Intel Core i5 | standard configuration | [unitree.com](https://www.unitree.com/b2) |
| Computer (user development) | Intel Core i7 | standard configuration | [unitree.com](https://www.unitree.com/b2) |
| Optional compute | Multiple brands and models available: Intel Core i7 or NVIDIA Orin NX (maximum up to 3 devices) | optional configuration | [unitree.com](https://www.unitree.com/b2) |
| OTA updates | Continuous OTA software upgrade and update |  | [unitree.com](https://www.unitree.com/b2) |

### Connectivity & Interfaces

| Spec | Value | Note | Source |
|---|---|---|---|
| Gigabit Ethernet | 4 port | 1000M-Base-Ethernet ×4 | [unitree.com](https://www.unitree.com/b2) |
| USB 3.0 | 4 ports |  | [unitree.com](https://www.unitree.com/b2) |

### Payload & Mounting

| Spec | Value | Note | Source |
|---|---|---|---|
| Power outputs | 12V ×4; 5V ×1; 24V ×4; BAT ×1 |  | [unitree.com](https://www.unitree.com/b2) |

### Actuation & Joints

| Spec | Value | Note | Source |
|---|---|---|---|
| Max joint torque | 360 N·m | about; "170 % increase in joint performance" | [unitree.com](https://www.unitree.com/b2) |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Intended use | Civilian robot; dangerous modifications or hazardous use prohibited |  | [unitree.com](https://www.unitree.com/b2) |

## Documents

- [Unitree B2 product page (parameter table)](https://www.unitree.com/b2)

## Variants

- **B2-Ex** — Explosion-proof variant of B2 for mining and hazardous areas: chassis 1085×685×710 mm, approx. 130 kg, 12 DoF, 60 Ah (3,072 Wh) battery, ≥7 h endurance, 40 kg walking payload (70 kg maximum), 0–1 m/s, 45° slope, 20–25 cm stairs, IP66, Ex db mb IIB T4 Gb. Inspection-solution version 1320×685×965 mm, approx. 170 kg, ≥4 h with 40 kg payload, Ex db eb ib mb IIB T4 Gb. ([maker page](https://www.unitree.com/B2-Ex))

## Notes

Unitree B2 page (checked 2026-11-17): standing about 1098 x 450 x 645 mm, 60 kg with battery, battery 45 Ah (2250 Wh) at 58 V, 4-6 h, >6 m/s in special configurations, IP67, -20 to 55 C, standing load >=120 kg and walking load >40 kg (40 kg recorded is the walking figure). The page states no degrees of freedom. Terrain (issue #166): continuous stair climbing stated as 20–25 cm, kept at the lower bound; slope stated as > 45°. Explosion-proof B2-Ex added as a variant on 2026-12-23 against unitree.com/B2-Ex (botupyourlife lists it as Unitree B2-Ex).

## Sources

- Official page: [unitree.com](https://www.unitree.com/b2)
- [github.com](https://github.com/unitreerobotics/unitree_sdk2)
- [github.com](https://github.com/unitreerobotics/unitree_ros2)
- [github.com](https://github.com/unitreerobotics/unitree_ros/blob/master/robots/b2_description/urdf/b2_description.urdf)
- [github.com](https://github.com/unitreerobotics/unitree_ros/blob/master/robots/b2_description_mujoco/xml/b2.xml)
- [github.com](https://github.com/unitreerobotics/unitree_sdk2_python)
- [github.com](https://github.com/unitreerobotics/unitree_ros)
- [github.com](https://github.com/unitreerobotics/unitree_mujoco)
- [younginmobility.com](https://www.younginmobility.com/)
- [github.com](https://github.com/unitreerobotics/unitree_mujoco/blob/main/unitree_robots/b2/b2.xml)
- [github.com](https://github.com/unitreerobotics/unitree_model/blob/main/B2/usd/B2.usd)
- [unitree.com](https://www.unitree.com/B2-Ex)

Listed by these directories (discovery only, never used as a spec source):

- [botupyourlife.com](https://botupyourlife.com/en/robots/unitree-b2-ex/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-25). Source repository: https://github.com/htcrefactor/robot-catalog*
