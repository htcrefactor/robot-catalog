# DEEP Robotics LYNX M20

> Industrial wheel-legged quadruped for power inspection, emergency response and field work; 5 m/s lab-tested max (2 m/s operating), 80 cm single step, hot-swap batteries; M20 Pro manual lists 35 kg.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=deep-robotics-lynx-m20
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/deep-robotics-lynx-m20.json
- Category: Wheel-legged
- Locomotion: Wheel-legged
- Manufacturer: DEEP Robotics (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 820 mm |
| Width | 430 mm |
| Height | 570 mm |
| Weight | 33 kg |
| Payload | 15 kg |
| Max speed | 5 m/s (18.0 km/h) |
| Wheel diameter | 178 mm |
| Wheels | 4 |
| Degrees of freedom | 16 |
| Max slope | 45 ° |
| Max step height | 800 mm |
| Stairs | yes |
| Max stair riser | 250 mm |
| Runtime | 3 h |
| IP rating | IP66 |
| Status | Commercial |
| Price | Price on request |
| API | yes |
| SDK languages | C++ |
| Simulation models | URDF, MJCF, USD |
| API access | open |
| Compute | Dual octa-core 64-bit industrial processors (16GB+128GB) ×2 (M20 Pro: ×3) |
| Sensors | 96-line LiDAR ×2, Wide-angle camera ×2 |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Battery and charging

- Swappable battery: yes
- Full charge time: 90 min
- Auto-dock: yes
- Dock type: charging dock

Only battery and charging values the maker states are recorded here. Capacity is in Wh, full charge time in minutes (upper bound of a stated range), and a value the maker does not state is left out rather than estimated. Nothing is scored or ranked.

## Official downloads

- manual · en — [Lynx M20 Pro user manual V1.0.2 (PDF)](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · [archived copy](https://web.archive.org/web/20251130084818/https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf)
- urdf · en — [M20 URDF (deep_robotics_model)](https://github.com/DeepRoboticsLab/deep_robotics_model/blob/main/M20/urdf/M20.urdf)
- mjcf · en — [M20 MJCF model (deep_robotics_model)](https://github.com/DeepRoboticsLab/deep_robotics_model/blob/main/M20/mjcf/M20.xml)
- other · en — [M20 USD asset (deep_robotics_model)](https://github.com/DeepRoboticsLab/deep_robotics_model/blob/main/M20/usd/M20.usd)
- sdk · en — [DEEP Robotics SDK (sdk_deploy)](https://github.com/DeepRoboticsLab/sdk_deploy)

Only documents the maker publishes on its own site, documentation site or repository are listed here. A mirror, reseller or community copy is never linked, and a robot whose maker publishes none has no list rather than a guessed link.

## Product lineage

- Product family: Lynx
- Maker source: [deeprobotics.cn](https://www.deeprobotics.cn/en/index/lynx.html) · [archived copy](https://web.archive.org/web/20261020150110/https://www.deeprobotics.cn/en/index/lynx.html)

Only the maker's own product family name and the predecessor/successor models the maker's page states are recorded here; a relation the maker does not state is left out. Nothing is scored or ranked.

## Support & warranty

- Warranty period: 1 year main unit; 6 months battery & joints
- Warranty scope: Major components covered; shell, feet, wear parts, transport case and accessories are not covered; paid after-sales service beyond the warranty
- Service model: Contact after-sales support for remote diagnosis first; if unresolved, send the robot in for repair (postage paid by the customer first; free when the fault is a quality defect)
- Maker source: [deeprobotics.us](https://www.deeprobotics.us/products/)

Only what the maker states on its own page or document is recorded here: warranty period, what the warranty covers, service model, software-support policy and spare-part availability. A value the maker does not state is left out, and nothing is scored or ranked.

## Full spec sheet

69 values from 2 documents, checked against maker sources on 2026-11-04.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Variants | LYNX M20; LYNX M20 Pro |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Length | 820 mm | standing | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Width | 430 mm | standing | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Height (standing) | 570 mm |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Weight (with battery) | 33 kg | M20; M20 Pro manual lists 35 kg | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Height (sitting) | 185 mm | M20 Pro manual: sitting size 820 × 600 × 185 mm | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §1.4 p.7 |
| Width (sitting) | 600 mm | M20 Pro manual, sitting | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §1.4 p.7 |
| Tyre size | 7 inch | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §1.4 p.7 |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Payload capacity | 15 kg |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Maximum load capacity | 50 kg | extreme test data per manual | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Maximum speed (lab-tested) | 5 m/s |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Safe operational speed | 2 m/s | max working speed; Basic gait max 2.0 m/s | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Degrees of freedom | 16 |  | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §1.1 |

### Terrain & Navigation Limits

| Spec | Value | Note | Source |
|---|---|---|---|
| Max continuous stair height | 25 cm |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Max continuous stair slope | ±45 ° | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §1.4 p.7 |
| Max single-step height | 80 cm | High Obstacles gait supports platforms ≤80 cm | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Maximum slope | 45 ° | varies with flooring material | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Mapping | 360° point-cloud surround view / mapping |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Unloaded endurance | 3 h | 15 km; dual battery | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Unloaded range | 15 km |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Loaded endurance (15 kg) | 2.5 h | 12 km | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Loaded range (15 kg) | 12 km |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Battery capacity | 4.5 Ah | each battery, ideal at 25 °C (M20 Pro manual) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §1.4 p.7 |
| Nominal battery voltage | 72 V | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §1.4 p.7 |
| Batteries | 2 | replaceable; hot-swap while powered on | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §1.2, §2.2 |
| Hot-swappable batteries | yes |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Low-battery thresholds | Warning <20%; protection mode (lies down) <5% | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §2.6.4 |
| Battery storage | Store at 60% charge; recharge to 60% every 3 months; storage mode via 20 s button press | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §3.2 |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charging time (single battery) | 1.5 h | manual: 1.5–2 h per battery; dual batteries can charge simultaneously | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Charger input | 100–240 V | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §1.4 p.7 |
| Charger output | 84 V / 3 A | per battery | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §1.4 p.7 |
| Recommended charging temperature | 0 to 40 °C | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §2.2 p.14 |
| Autonomous charging | Supported (optional) | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §1.4 p.7 |

### Environment & Protection

| Spec | Value | Note | Source |
|---|---|---|---|
| Ingress protection | IP66 | only with both batteries installed; no immersion | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Operating temperature | −20 to 55 °C |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Prohibited conditions | No fog, snow, lightning, sandstorm, windstorm; no strong EMI or Wi-Fi interference; avoid ice/glass/tile | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §3.1 |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| LiDAR | Dual 96-line units |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| LiDAR FOV | 360 × 90 ° |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| LiDAR point rate | 860,000 pts/s | ~ | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Cameras | Dual wide-angle cameras |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| Computing power | Dual octa-core 64-bit industrial processors (16 GB + 128 GB) × 2 | M20 Pro: 3 industrial-grade hosts | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| RAM | 16 GB | per processor | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Storage | 128 GB | per processor | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| OTA upgrades | Supported |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |

### Connectivity & Interfaces

| Spec | Value | Note | Source |
|---|---|---|---|
| Image transmission | RF image transmission |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Electrical ports | 72 V power input; Gigabit Ethernet |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Ethernet | Gigabit Ethernet |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Communication interfaces | Ethernet; Wi-Fi; USB 3.0 | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §1.4 p.7 |

### Payload & Mounting

| Spec | Value | Note | Source |
|---|---|---|---|
| Power supply rails | 72 V; 24 V; 5 V (USB) | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §1.4 p.7 |
| Payload interfaces | 72V; LAN1; LAN2+24V; LAN3+24V; LAN4+24V; LAN5+24V; USB3.0 Type-C | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §2.8 p.22 |
| Max payload power | 360 W | total; 24 V rail ≤250 W | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §2.8 p.22 |
| Payload mounting envelope | 270 × 165 × 300 mm | mounting rail area, height ≤30 cm | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §2.8 p.21 |
| Recommended max mounted payload | 15 kg |  | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §2.8 p.21 |
| Mounting rails | Yes (threaded holes on back) | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §1.3, §2.8 |

### Actuation & Joints

| Spec | Value | Note | Source |
|---|---|---|---|
| Motors per leg | 4 | HipX, HipY, Knee, wheel | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §1.1 |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Obstacle avoidance | Omnidirectional |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Emergency stop | Soft e-stop (controller) and hard e-stop button at rear | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §2.6 |
| Overtemperature protection | Auto stop and lie down when motor/driver/battery/CPU overheat | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §2.6.3 |
| Minimum safe distance | 2 m | keep people/objects >2 m away | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §2.1.1 |

### Controls & Operation

| Spec | Value | Note | Source |
|---|---|---|---|
| Gaits | Basic (≤2.0 m/s); Stair; High Obstacles (≤80 cm platforms) | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · p.11 |
| Controller | Handheld controller with app (camera dual-view, joint parameters, flashlight) | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §2.4 |

### Audio, Lights & HMI

| Spec | Value | Note | Source |
|---|---|---|---|
| Lighting | Front/rear bidirectional lighting (flashlight ×2) |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |
| Indicator lights | 2 (head and tail), white/yellow/red states | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §1.6 |

### Transport & Storage

| Spec | Value | Note | Source |
|---|---|---|---|
| Product list | Robot; controller; 2 replaceable batteries; charging hub; transport case; warranty card; manual; certificate; cable kit | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §1.2 |
| Carrying | Two people, grip upper and lower legs | Lynx M20 Pro User Manual V1.0.2 (shared platform; Pro variant) | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §2.1.2 |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Price | Price on request |  | [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) |

### Support & warranty

| Spec | Value | Note | Source |
|---|---|---|---|
| Warranty period | 1 year main unit; 6 months battery & joints | LYNX M20 manual: joint module 6 months; replaceable battery, cameras, lidar, control system 1 year (from date of receipt) | [deeprobotics.us](https://www.deeprobotics.us/products/) |
| Warranty scope | Major components covered; shell, feet, wear parts, transport case and accessories are not covered; paid after-sales service beyond the warranty |  | [deeprobotics.us](https://www.deeprobotics.us/products/) |
| Service model | Contact after-sales support for remote diagnosis first; if unresolved, send the robot in for repair (postage paid by the customer first; free when the fault is a quality defect) |  | [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · §6 |

## Documents

- [DEEP Robotics LYNX M20 product page (US partner site, spec list)](https://www.deeprobotics.us/products/lynx-m20) · [archived copy](https://web.archive.org/web/20260226113131/https://www.deeprobotics.us/products/lynx-m20)
- [Lynx M20 Pro User Manual V1.0.2](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · [archived copy](https://web.archive.org/web/20251130084818/https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf)

## Notes

DEEP Robotics Lynx M20 product page (checked 2026-11-17): standing 820 x 430 x 570 mm, 33 kg with battery, payload 15 kg (maximum load 50 kg), 3 h / 15 km unloaded and 2.5 h / 12 km at 15 kg, 5 m/s lab-tested with 2 m/s safe operational speed, 25 cm continuous stair height, 80 cm single step, 45 deg slope, dual 96-line LiDAR and dual wide-angle cameras, dual octa-core processors, IP66, -20 to 55 C, 72 V input, 1.5 h single-battery charge. DoF (16) comes from the M20 Pro user manual, not the product page; battery capacity is not published.

## Sources

- Official page: [deeprobotics.cn](https://www.deeprobotics.cn/en/index/lynx.html) · [archived copy](https://web.archive.org/web/20261020150110/https://www.deeprobotics.cn/en/index/lynx.html)
- [deeprobotics.us](https://www.deeprobotics.us/products/lynx-m20) · [archived copy](https://web.archive.org/web/20260226113131/https://www.deeprobotics.us/products/lynx-m20)
- [deeprobotics.us](https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf) · [archived copy](https://web.archive.org/web/20251130084818/https://www.deeprobotics.us/wp-content/uploads/2025/08/Lynx-M20-Pro-User-Manual-V1.0.2-0.pdf)
- [github.com](https://github.com/DeepRoboticsLab/deep_robotics_model/blob/main/M20/urdf/M20.urdf)
- [github.com](https://github.com/DeepRoboticsLab/deep_robotics_model/blob/main/M20/mjcf/M20.xml)
- [github.com](https://github.com/DeepRoboticsLab/deep_robotics_model/blob/main/M20/usd/M20.usd)
- [github.com](https://github.com/DeepRoboticsLab/sdk_deploy)
- [deeprobotics.us](https://www.deeprobotics.us/products/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-26). Source repository: https://github.com/htcrefactor/robot-catalog*
