# Unitree Robotics Go2 EDU

> Research and education version of Go2 with secondary-development access, foot force sensors and a long-endurance battery.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=unitree-go2-edu
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/unitree-go2-edu.json
- Category: Quadruped
- Locomotion: Legged
- Manufacturer: Unitree Robotics (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 700 mm |
| Width | 310 mm |
| Height | 400 mm |
| Weight | 15 kg |
| Payload | 8 kg |
| Max speed | 3.7 m/s (13.3 km/h) |
| Degrees of freedom | 12 |
| Max slope | 40 ° |
| Max step height | 160 mm |
| Runtime | 2 h |
| Status | Commercial |
| Price | contact sales |
| API | yes |
| SDK | yes |
| SDK name | unitree_sdk2 |
| ROS | yes |
| ROS 2 | yes |
| ROS distributions | foxy, humble |
| SDK languages | C++, Python |
| Simulation models | URDF, MuJoCo, USD, Isaac Sim |
| API access | open |
| On-board compute | yes |
| Compute | 8-core high-performance CPU; optional high-compute module (e.g. NVIDIA Orin, 40-100 TOPS) |
| Sensors | 4D LiDAR L2, HD wide-angle camera, Depth camera, Foot-end force sensors |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Battery and charging

- Auto-dock: yes
- Dock type: charging dock

Only battery and charging values the maker states are recorded here. Capacity is in Wh, full charge time in minutes (upper bound of a stated range), and a value the maker does not state is left out rather than estimated. Nothing is scored or ranked.

## Official downloads

- urdf · en — [Go2 URDF (unitree_ros)](https://github.com/unitreerobotics/unitree_ros/blob/master/robots/go2_description/urdf/go2_description.urdf)
- other · en — [unitree_mujoco simulator (Go2 model)](https://github.com/unitreerobotics/unitree_mujoco)
- sdk · en — [unitree_sdk2 (C++/Python SDK)](https://github.com/unitreerobotics/unitree_sdk2)
- other · en — [Go2 USD asset (unitree_model)](https://github.com/unitreerobotics/unitree_model/blob/main/Go2/usd/go2.usd)
- other · en — [unitree_rl_lab (Isaac Lab training environment)](https://github.com/unitreerobotics/unitree_rl_lab)

Only documents the maker publishes on its own site, documentation site or repository are listed here. A mirror, reseller or community copy is never linked, and a robot whose maker publishes none has no list rather than a guessed link.

## Product lineage

- Product family: Go2
- Maker source: [unitree.com](https://www.unitree.com/go2)

Only the maker's own product family name and the predecessor/successor models the maker's page states are recorded here; a relation the maker does not state is left out. Nothing is scored or ranked.

## Support & warranty

- Warranty period: 12 months
- Warranty scope: Defects under normal use; excludes misuse, unauthorised modification or disassembly, non-original parts, water or dust ingress, falls and developer-mode programs (Unitree after-sales terms)
- Service model: Ship-in after-sales service: send the product to Unitree, which tests it and repairs or replaces parts; online repair requests via the Unitree service console
- Maker source: [unitree.com](https://www.unitree.com/go2)

Only what the maker states on its own page or document is recorded here: warranty period, what the warranty covers, service model, software-support policy and spare-part availability. A value the maker does not state is left out, and nothing is scored or ranked.

## Full spec sheet

73 values from 2 documents, checked against maker sources on 2026-11-04.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Manufacturer | Unitree Robotics (Hangzhou Yushu Technology Co., Ltd.) |  | [unitree.com](https://www.unitree.com/go2) |
| Variants | Go2 AIR; Go2 PRO; Go2 X; Go2 EDU | "Available in diverse configurations" | [unitree.com](https://www.unitree.com/go2) |
| Model | Go2 EDU |  | [unitree.com](https://www.unitree.com/go2) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Length (standing) | 70 cm | dimension of standing 70 × 31 × 40 cm | [unitree.com](https://www.unitree.com/go2) |
| Width (standing) | 31 cm |  | [unitree.com](https://www.unitree.com/go2) |
| Height (standing) | 40 cm |  | [unitree.com](https://www.unitree.com/go2) |
| Length (crouching) | 76 cm | dimension of crouching 76 × 31 × 20 cm | [unitree.com](https://www.unitree.com/go2) |
| Height (crouching) | 20 cm |  | [unitree.com](https://www.unitree.com/go2) |
| Weight (with battery) | 15 kg | about | [unitree.com](https://www.unitree.com/go2) |
| Material | Aluminium alloy + high strength engineering plastic |  | [unitree.com](https://www.unitree.com/go2) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Degrees of freedom | 12 | 12 joint motors | [unitree.com](https://www.unitree.com/go2) |
| Advanced AI gaits | Upside-down walking, adaptive roll-over, climbing over obstacles (AI mode) | learned via large-scale AI simulation training | [unitree.com](https://www.unitree.com/go2) |
| Payload | 8 kg | ≈8 kg | [unitree.com](https://www.unitree.com/go2) |
| Maximum payload | 12 kg | MAX ~12 kg | [unitree.com](https://www.unitree.com/go2) |
| Speed | 0–3.7 m/s |  | [unitree.com](https://www.unitree.com/go2) |
| Maximum speed | 5 m/s | MAX ~5 m/s; "Max running speed approx. 5 m/s (tested in lab)" | [unitree.com](https://www.unitree.com/go2) |

### Terrain & Navigation Limits

| Spec | Value | Note | Source |
|---|---|---|---|
| 3D LiDAR mapping | Point-cloud map construction with L2 LiDAR and app; specify a path for autonomous movement |  | [unitree.com](https://www.unitree.com/go2) |
| Recommended max stair height | 16 cm | not recommended to walk stairs higher than 16 cm | [static1.squarespace.com](https://static1.squarespace.com/static/5e76e0c52a318c0c1a850442/t/6670b6185e6f531946071db4/1718662712134/GO2+Edu+User+Manual.pdf) · Cautions p.20 |
| Max climb/drop height | 16 cm | about | [unitree.com](https://www.unitree.com/go2) |
| Max climb angle | 40 ° |  | [unitree.com](https://www.unitree.com/go2) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Voltage | 28–33.6 V |  | [unitree.com](https://www.unitree.com/go2) |
| Working maximum power | 3,000 W | about | [unitree.com](https://www.unitree.com/go2) |
| Smart battery | 15,000 mAh | long endurance | [unitree.com](https://www.unitree.com/go2) |
| Battery life | 2–4 h | about | [unitree.com](https://www.unitree.com/go2) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charging pile compatibility | yes |  | [unitree.com](https://www.unitree.com/go2) |
| Charger | Fast charge 33.6 V 9 A |  | [unitree.com](https://www.unitree.com/go2) |

### Environment & Protection

| Spec | Value | Note | Source |
|---|---|---|---|
| Operating temperature | 5 to 35 °C | run in good weather; do not run in fog, snow, rain, thunder, sandstorm etc. | [static1.squarespace.com](https://static1.squarespace.com/static/5e76e0c52a318c0c1a850442/t/6670b6185e6f531946071db4/1718662712134/GO2+Edu+User+Manual.pdf) · Safety Instructions p.2 |
| Water resistance | Not waterproof | do not run with water on the ground, in rain, snow or wet conditions; not dustproof or waterproof for storage | [static1.squarespace.com](https://static1.squarespace.com/static/5e76e0c52a318c0c1a850442/t/6670b6185e6f531946071db4/1718662712134/GO2+Edu+User+Manual.pdf) · p.2, p.21 |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| LiDAR | Unitree 4D LiDAR L2 (super-wide-angle) | standard on all versions; the 2023 EDU manual describes the earlier L1 (360° × 90°) | [unitree.com](https://www.unitree.com/go2) |
| LiDAR field of view | 360 × 96 ° | hemispherical ultra-wide recognition | [unitree.com](https://www.unitree.com/go2) |
| LiDAR minimum detection distance | 0.05 m | minimum detection distance as low as 0.05 m | [unitree.com](https://www.unitree.com/go2) |
| Camera | HD wide-angle camera |  | [unitree.com](https://www.unitree.com/go2) |
| Foot-end force sensor | yes |  | [unitree.com](https://www.unitree.com/go2) |
| GPS | yes | part of 4G module | [unitree.com](https://www.unitree.com/go2) |
| Depth camera | 1 | standard on EDU | [unitree.com](https://www.unitree.com/go2) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| OTA updates | Upgraded intelligent OTA (cloud-based, with user authorisation) |  | [unitree.com](https://www.unitree.com/go2) |
| Graphical programming | yes |  | [unitree.com](https://www.unitree.com/go2) |
| Secondary development | yes | see secondary development manual | [unitree.com](https://www.unitree.com/go2) |
| Basic computing power | 8-core high-performance CPU | supports advanced mode, AI mode, 3D LiDAR mapping, etc. | [unitree.com](https://www.unitree.com/go2) |
| High computing power module | Multiple brands and models available, such as NVIDIA Jetson Orin (40–100 TOPS) | accessory | [unitree.com](https://www.unitree.com/go2) |
| Expansion module compute | 40–100 TOPS | Orin Nano 8GB / Orin NX 16GB expansion dock | [static1.squarespace.com](https://static1.squarespace.com/static/5e76e0c52a318c0c1a850442/t/6670b6185e6f531946071db4/1718662712134/GO2+Edu+User+Manual.pdf) · p.4, p.7 |

### Connectivity & Interfaces

| Spec | Value | Note | Source |
|---|---|---|---|
| Image transmission | RTT 2.0 HD real-time image transmission | quality varies with network environment | [unitree.com](https://www.unitree.com/go2) |
| Wi-Fi | Wi-Fi 6, dual-band |  | [unitree.com](https://www.unitree.com/go2) |
| Bluetooth | 5.2 / 4.2 / 2.1 |  | [unitree.com](https://www.unitree.com/go2) |
| 4G module (with GPS) | yes | built-in 4G and eSIM | [unitree.com](https://www.unitree.com/go2) |
| Back interfaces | DC 28.8 V power output; RJ45 Ethernet; SBUS | EDU only | [static1.squarespace.com](https://static1.squarespace.com/static/5e76e0c52a318c0c1a850442/t/6670b6185e6f531946071db4/1718662712134/GO2+Edu+User+Manual.pdf) · p.7 |
| Ethernet | Standard RJ45 interface (to user PC / Orin module) |  | [static1.squarespace.com](https://static1.squarespace.com/static/5e76e0c52a318c0c1a850442/t/6670b6185e6f531946071db4/1718662712134/GO2+Edu+User+Manual.pdf) · p.7 |

### Payload & Mounting

| Spec | Value | Note | Source |
|---|---|---|---|
| Power output | 28.8 V | DC output connected to Orin NX 8/16GB module BAT input | [static1.squarespace.com](https://static1.squarespace.com/static/5e76e0c52a318c0c1a850442/t/6670b6185e6f531946071db4/1718662712134/GO2+Edu+User+Manual.pdf) · p.7 |

### Actuation & Joints

| Spec | Value | Note | Source |
|---|---|---|---|
| Joint motors | 12 | aluminum knee joint motor, 12 sets | [unitree.com](https://www.unitree.com/go2) |
| Range of motion (body) | −48 to 48 ° |  | [unitree.com](https://www.unitree.com/go2) |
| Range of motion (thigh) | −200 to 90 ° |  | [unitree.com](https://www.unitree.com/go2) |
| Range of motion (shank) | −156 to −48 ° |  | [unitree.com](https://www.unitree.com/go2) |
| Intra-joint circuit (knee) | yes |  | [unitree.com](https://www.unitree.com/go2) |
| Joint heat pipe cooler | yes |  | [unitree.com](https://www.unitree.com/go2) |
| Max joint torque | 45 N·m | about; maximum torque of the largest joint motor; varies across the 12 joint motors | [unitree.com](https://www.unitree.com/go2) |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Intelligent detection and avoidance | yes |  | [unitree.com](https://www.unitree.com/go2) |
| Intended use | Civilian robot; not a toy; not for persons under 14; dangerous modifications or hazardous use prohibited |  | [unitree.com](https://www.unitree.com/go2) |

### Controls & Operation

| Spec | Value | Note | Source |
|---|---|---|---|
| Basic actions | yes |  | [unitree.com](https://www.unitree.com/go2) |
| Wireless vector positioning tracking module | yes |  | [unitree.com](https://www.unitree.com/go2) |
| ISS 2.0 intelligent side-follow system | yes | positioning accuracy upgraded 50 %; remote control distance over 30 m in open environment without interference | [unitree.com](https://www.unitree.com/go2) |
| Manual controller | Included |  | [unitree.com](https://www.unitree.com/go2) |
| Side-follow max speed | 1.5 m/s (slow mode); 3.0 m/s (fast mode) | companion remote control follow mode | [static1.squarespace.com](https://static1.squarespace.com/static/5e76e0c52a318c0c1a850442/t/6670b6185e6f531946071db4/1718662712134/GO2+Edu+User+Manual.pdf) · p.17 |

### Audio, Lights & HMI

| Spec | Value | Note | Source |
|---|---|---|---|
| Front lamp | yes |  | [unitree.com](https://www.unitree.com/go2) |
| Head indicator light | Status indication by head light colour (e.g. slow yellow flash = low battery, auto crouch within 10 min) |  | [static1.squarespace.com](https://static1.squarespace.com/static/5e76e0c52a318c0c1a850442/t/6670b6185e6f531946071db4/1718662712134/GO2+Edu+User+Manual.pdf) · p.6 |
| Voice function | yes | offline voice interaction, commands, intercom and music play | [unitree.com](https://www.unitree.com/go2) |

### Transport & Storage

| Spec | Value | Note | Source |
|---|---|---|---|
| Auto-scaling strap | no |  | [unitree.com](https://www.unitree.com/go2) |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Regional note | 4G function of non-Chinese-mainland version supports only 43 European countries (except Ukraine) and some Asian regions | footnote [10] | [unitree.com](https://www.unitree.com/go2) |
| Price | Contact sales expert |  | [unitree.com](https://www.unitree.com/go2) |
| Package contents | Robot, quick charger, long-endurance battery (15000 mAh), display stand, 4 spare foot ends, luggage case, companion remote control, handheld remote control, Type-C cable (1 m), spanner, manual, certificate, warranty card |  | [static1.squarespace.com](https://static1.squarespace.com/static/5e76e0c52a318c0c1a850442/t/6670b6185e6f531946071db4/1718662712134/GO2+Edu+User+Manual.pdf) · p.3 |
| Optional accessories | Expansion Dock Orin Nano 8GB; Expansion Dock Orin NX 16GB; MID360 LiDAR; XT16 LiDAR; depth camera; controller (screen + camera); 3-in-1 controller (screen + 2 cameras); servo arm D1 |  | [static1.squarespace.com](https://static1.squarespace.com/static/5e76e0c52a318c0c1a850442/t/6670b6185e6f531946071db4/1718662712134/GO2+Edu+User+Manual.pdf) · p.4 |

### Support & warranty

| Spec | Value | Note | Source |
|---|---|---|---|
| Warranty period | 12 months | see product warranty brochure | [unitree.com](https://www.unitree.com/go2) |
| Warranty scope | Defects under normal use; excludes misuse, unauthorised modification or disassembly, non-original parts, water or dust ingress, falls and developer-mode programs (Unitree after-sales terms) |  | [unitree.com](https://www.unitree.com/terms/) |
| Service model | Ship-in after-sales service: send the product to Unitree, which tests it and repairs or replaces parts; online repair requests via the Unitree service console |  | [unitree.com](https://www.unitree.com/terms/) |

## Documents

- [Unitree Go2 product page (parameter table AIR / PRO / X / EDU)](https://www.unitree.com/go2)
- [Unitree Go2 EDU User Manual (© 2023 Unitree Robotics; hosted by reseller)](https://static1.squarespace.com/static/5e76e0c52a318c0c1a850442/t/6670b6185e6f531946071db4/1718662712134/GO2+Edu+User+Manual.pdf)

## Notes

Unitree Go2 page comparison table (EDU column, checked 2026-11-17): 70 x 31 x 40 cm, about 15 kg, payload about 8 kg (max ~12 kg), 0-3.7 m/s (max ~5 m/s), 12 joint motors, long-endurance 15000 mAh battery, about 2-4 h (2 h recorded is the lower bound), foot-end force sensor, depth camera, secondary development supported; optional Orin module 40-100 TOPS. Only EDU supports the full SDK and secondary development.

## Sources

- Official page: [unitree.com](https://www.unitree.com/go2)
- [github.com](https://github.com/unitreerobotics/unitree_sdk2)
- [github.com](https://github.com/unitreerobotics/unitree_ros2)
- [github.com](https://github.com/unitreerobotics/unitree_ros/blob/master/robots/go2_description/urdf/go2_description.urdf)
- [github.com](https://github.com/unitreerobotics/unitree_mujoco)
- [github.com](https://github.com/unitreerobotics/unitree_sdk2_python)
- [github.com](https://github.com/unitreerobotics/unitree_ros)
- [younginmobility.com](https://www.younginmobility.com/)
- [github.com](https://github.com/unitreerobotics/unitree_model/blob/main/Go2/usd/go2.usd)
- [github.com](https://github.com/unitreerobotics/unitree_rl_lab)
- [unitree.com](https://www.unitree.com/terms/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-26). Source repository: https://github.com/htcrefactor/robot-catalog*
