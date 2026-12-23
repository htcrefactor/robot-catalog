# Robot.com (formerly Kiwibot) Kiwibot

> Small cooler-sized campus sidewalk robot delivering food and drinks, remotely supervised.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=kiwibot-kiwibot
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/kiwibot-kiwibot.json
- Category: Outdoor delivery
- Locomotion: Wheeled
- Manufacturer: Robot.com (formerly Kiwibot) (United States)
- Verification: unconfirmed — no maker source found yet

## Core specs

| Field | Value |
|---|---|
| Weight | 20.5 kg |
| Payload | 4 kg |
| Max speed | 1.08 m/s (3.9 km/h) |
| Status | Commercial |
| Price | per campus operator FAQ: speed 'up to 2 mi/h (3.9 km/h)' (inconsistent; km/h value used), payload 3-4 kg |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Full spec sheet

38 values from 4 documents, checked against maker sources on 2026-11-04.

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Length | 532 mm | 20.9 in; Kiwibot PDD spec in July 2022 Maryland emergency response plan | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.1–2 |
| Width | 403 mm | 15.8 in | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.1–2 |
| Height without flag | 566.5 mm | 22.3 in | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.1–2 |
| Height with flag | 32.5 in | as printed in spec table | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |
| Weight with battery | 18.2 kg | 40 lb (p.1); spec table: 45.1 lb | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.1 |
| Weight without battery | 37.9 lb |  | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |
| Weight (empty) | approx. 20.5 kg | 45 lb, campus FAQ | [usi.sodexomyway.com](https://usi.sodexomyway.com/en-us/kiwibot/frequently-asked-questions) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Compartment payload | 3–4 kg | 6–8 lb, campus FAQ | [usi.sodexomyway.com](https://usi.sodexomyway.com/en-us/kiwibot/frequently-asked-questions) |
| Speed | 1.9 mph | 2022 spec table; campus FAQ: up to 2 mi/h (3.9 km/h) | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |
| Movement | 4-wheel differential drive |  | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |
| Wheels | 4 |  | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Battery assembly mass | 3.3 kg | 6.6 lb | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.1 |
| Battery | 14.8 V, 39.8 Ah, 589 Wh |  | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |
| Battery voltage | 14.8 V |  | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |
| Battery life | approx. 7 h | 2022 spec | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |
| Battery life | 10–12 h | current R-kiwi | [robot.com](https://www.robot.com/r-kiwi) |
| Battery protection | Battery Protector 3000 (prevents reverse current/voltage in parallel packs) |  | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Wireless charging | Wireless charging system available | current R-kiwi | [robot.com](https://www.robot.com/r-kiwi) |

### Environment & Protection

| Spec | Value | Note | Source |
|---|---|---|---|
| Rain operation | yes | ability to operate in rain | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |
| Night operation | yes | ability to operate in darkness | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| LiDAR | 2D LiDAR | 2022 spec; current R-kiwi: superwide-angle 3D LiDAR | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |
| LiDAR (current) | Superwide-angle 3D LiDAR |  | [robot.com](https://www.robot.com/r-kiwi) |
| Distance sensors | 3 |  | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |
| Cliff sensors | 2 |  | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |
| Stereo camera | 1 |  | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |
| Cameras | 5 | 2 front (zoom), 2 sides, 1 back (2022); current R-kiwi: six HD cameras | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) |
| Cameras (current) | 6 | HD | [robot.com](https://www.robot.com/r-kiwi) |
| GPS | yes |  | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| Compute | NVIDIA-powered |  | [robot.com](https://www.robot.com/r-kiwi) |

### Payload & Mounting

| Spec | Value | Note | Source |
|---|---|---|---|
| Cargo space (L×W×H) | 295 × 295 × 220 mm | 19.2 L | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.1 |
| Cargo capacity | 19 L | current R-kiwi | [robot.com](https://www.robot.com/) |
| Cargo system | Plastic inner container and cooling system |  | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Disable procedure | Button underneath bot (left side) opens power-off menu; stops when someone stands in front |  | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) |

### Controls & Operation

| Spec | Value | Note | Source |
|---|---|---|---|
| Autonomy level | L2 (2022 spec); Level 4 (current Robot.com claim) |  | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |
| Teleoperation | Teleoperated assistance and observation throughout operation |  | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) |

### Audio, Lights & HMI

| Spec | Value | Note | Source |
|---|---|---|---|
| Display | Interactively animated eyes (expressive display) |  | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |
| Lights | Rear and flag alert lights |  | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |
| Sound | yes |  | [cav.mdot.maryland.gov](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf) · p.2 |

## Documents

- [Kiwibot Emergency Response Plan, Morgan State University (MDOT CAV, July 2022)](https://cav.mdot.maryland.gov/wp-content/uploads/2023/02/Kiwibot-July-2022-Emergency-Response-Plan-MSU-Baltimore.pdf)
- [Kiwibot FAQ (USI Sodexo campus page)](https://usi.sodexomyway.com/en-us/kiwibot/frequently-asked-questions)
- [R-kiwi product page (Robot.com)](https://www.robot.com/r-kiwi)
- [Robot.com home page](https://www.robot.com/)

## Sources

- [usi.sodexomyway.com](https://usi.sodexomyway.com/en-us/kiwibot/frequently-asked-questions)
- [robot.com](https://robot.com/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-23). Source repository: https://github.com/htcrefactor/robot-catalog*
