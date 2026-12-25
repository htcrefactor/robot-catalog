# Unitree Robotics H2-X

> Unitree's next-generation full-size security humanoid (about 170 cm, 65+ kg, 31 DoF) with dual hot-swappable batteries and a head LED display.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=unitree-h2-x
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/unitree-h2-x.json
- Category: Humanoid
- Locomotion: Legged
- Manufacturer: Unitree Robotics (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 245 mm |
| Width | 455 mm |
| Height | 1,725 mm |
| Weight | 65 kg |
| Payload | 7 kg |
| Degrees of freedom | 31 |
| Runtime | 4 h |
| Battery | 1,152 Wh |
| Released | 2026 |
| Status | Commercial |
| API | yes |
| SDK | yes |
| SDK languages | C++, Python |
| API access | open |
| On-board compute | yes |
| Compute | PC1 8-core CPU (platform functions); EDU: PC2 Intel Core i7 or Orin NX for user development; optional PC3 Thor T5000 or Orin AGX |
| Sensors | Binocular depth camera (head), Wide-angle monocular camera (chest), Array microphone |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Battery and charging

- Battery capacity (maker-stated): 1,152 Wh
- Battery chemistry: Li-ion
- Swappable battery: yes

Only battery and charging values the maker states are recorded here. Capacity is in Wh, full charge time in minutes (upper bound of a stated range), and a value the maker does not state is left out rather than estimated. Nothing is scored or ranked.

## Official downloads

- sdk · en — [unitree_sdk2 (C++/Python SDK)](https://github.com/unitreerobotics/unitree_sdk2)

Only documents the maker publishes on its own site, documentation site or repository are listed here. A mirror, reseller or community copy is never linked, and a robot whose maker publishes none has no list rather than a guessed link.

## Product lineage

- Product family: H2
- Maker source: [unitree.com](https://www.unitree.com/H2-X/)

Only the maker's own product family name and the predecessor/successor models the maker's page states are recorded here; a relation the maker does not state is left out. Nothing is scored or ranked.

## Support & warranty

- Warranty period: 8 months (H2-X); 12 months (H2-X EDU)
- Warranty scope: Defects under normal use; excludes misuse, unauthorised modification or disassembly, non-original parts, water or dust ingress, falls and developer-mode programs (Unitree after-sales terms)
- Service model: Ship-in after-sales service: send the product to Unitree, which tests it and repairs or replaces parts; online repair requests via the Unitree service console
- Maker source: [unitree.com](https://www.unitree.com/H2-X/)

Only what the maker states on its own page or document is recorded here: warranty period, what the warranty covers, service model, software-support policy and spare-part availability. A value the maker does not state is left out, and nothing is scored or ranked.

## Full spec sheet

52 values from 3 documents, checked against maker sources on 2026-12-16.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Variants | H2-X; H2-X EDU |  | [unitree.com](https://www.unitree.com/H2-X/) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Height (standing) | 1,725 mm | H x W x T 1725 x 455 x 245 mm; marketed as approx. 170 cm | [unitree.com](https://www.unitree.com/H2-X/) |
| Overall width | 455 mm |  | [unitree.com](https://www.unitree.com/H2-X/) |
| Depth | 245 mm |  | [unitree.com](https://www.unitree.com/H2-X/) |
| Weight (with battery) | 65 kg | 65+ kg; varies by model and configuration | [unitree.com](https://www.unitree.com/H2-X/) |
| Thigh length | 845 mm | Calf + thigh length | [unitree.com](https://www.unitree.com/H2-X/) |
| Single-arm length | 529 mm | Forearm + upper arm, excluding hand | [unitree.com](https://www.unitree.com/H2-X/) |
| Structural material | Aerospace-grade aluminium + high-strength engineering plastic + energy-absorbing cushioning material |  | [unitree.com](https://www.unitree.com/H2-X/) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Total degrees of freedom | 31 | Total joint motors | [unitree.com](https://www.unitree.com/H2-X/) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Battery type | Dual hot-swappable premium lithium batteries (low internal resistance) |  | [unitree.com](https://www.unitree.com/H2-X/) |
| Number of batteries | 2 |  | [unitree.com](https://www.unitree.com/H2-X/) |
| Battery capacity | 20 Ah | Dual battery total | [unitree.com](https://www.unitree.com/H2-X/) |
| Battery capacity | 1,152 Wh | Dual battery total (1.152 kWh) | [unitree.com](https://www.unitree.com/H2-X/) |
| Full-charge voltage | 67.2 V | Maximum voltage | [unitree.com](https://www.unitree.com/H2-X/) |
| Hot-swap battery | yes | Fast hot-swap; smart quick-release battery | [unitree.com](https://www.unitree.com/H2-X/) |
| Runtime per charge | 480 min | Static (standing), approx. 8 h | [unitree.com](https://www.unitree.com/H2-X/) |
| Runtime per charge | 240 min | Continuous walking, approx. 4 h (Unitree's Chinese page; the English page has stated about 8 h for both) | [unitree.com](https://www.unitree.com/H2-X/) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charging | Whole-body magnetic charging |  | [unitree.com](https://www.unitree.com/H2-X/) |
| Charger current | 7 A | Body magnetic charging | [unitree.com](https://www.unitree.com/H2-X/) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| Camera | Wide-FOV humanoid binocular camera (head); wide-angle monocular camera (chest); optional wide-FOV humanoid RGBD depth camera (chest) |  | [unitree.com](https://www.unitree.com/H2-X/) |
| Camera resolution | RGB 2064x1552 @30 fps; depth 544x448 @10 fps | Binocular camera | [unitree.com](https://www.unitree.com/H2-X/) |
| Camera FOV | RGB H156° V116° | Binocular camera | [unitree.com](https://www.unitree.com/H2-X/) |
| Camera resolution | 2048x2048 @30 fps | Monocular camera | [unitree.com](https://www.unitree.com/H2-X/) |
| Camera FOV | H100° V100° | Monocular camera | [unitree.com](https://www.unitree.com/H2-X/) |
| Microphone | Array microphone for voice interaction |  | [unitree.com](https://www.unitree.com/H2-X/) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| CPU | PC1: 8-core high-performance CPU (platform functions) |  | [unitree.com](https://www.unitree.com/H2-X/) |
| Computer | PC2: Intel Core i7 or Orin NX (user development, one of two); EDU |  | [unitree.com](https://www.unitree.com/H2-X/) |
| Optional compute | PC3: Thor T5000 or Orin AGX (optional, one of two) |  | [unitree.com](https://www.unitree.com/H2-X/) |
| OTA updates | yes | Intelligent OTA upgrades | [unitree.com](https://www.unitree.com/H2-X/) |
| Secondary development | EDU only |  | [unitree.com](https://www.unitree.com/H2-X/) |

### Connectivity & Interfaces

| Spec | Value | Note | Source |
|---|---|---|---|
| Wi-Fi | yes |  | [unitree.com](https://www.unitree.com/H2-X/) |
| Bluetooth | yes |  | [unitree.com](https://www.unitree.com/H2-X/) |

### Manipulation

| Spec | Value | Note | Source |
|---|---|---|---|
| Dexterous hand | Optional (multiple models), EDU configuration |  | [unitree.com](https://www.unitree.com/H2-X/) |
| Arm payload (peak) | 15 kg | approx.; varies by scenario and configuration | [unitree.com](https://www.unitree.com/H2-X/) |
| Arm payload | 7 kg | rated, approx.; varies by scenario and configuration | [unitree.com](https://www.unitree.com/H2-X/) |

### Actuation & Joints

| Spec | Value | Note | Source |
|---|---|---|---|
| DoF per leg | 6 |  | [unitree.com](https://www.unitree.com/H2-X/) |
| DoF per arm | 7 |  | [unitree.com](https://www.unitree.com/H2-X/) |
| Waist DoF | 3 |  | [unitree.com](https://www.unitree.com/H2-X/) |
| Head DoF | 2 |  | [unitree.com](https://www.unitree.com/H2-X/) |
| Joint output bearing | Industrial-grade crossed roller bearings (high precision, high load capacity) |  | [unitree.com](https://www.unitree.com/H2-X/) |
| Motor | Low-inertia high-speed inner-rotor permanent magnet synchronous motor |  | [unitree.com](https://www.unitree.com/H2-X/) |
| Max joint torque | 150 N·m | Arm joint, maximum; may vary by scenario and configuration | [unitree.com](https://www.unitree.com/H2-X/) |
| Max joint torque | 300 N·m | Leg joint, maximum; may vary by scenario and configuration | [unitree.com](https://www.unitree.com/H2-X/) |
| Cooling system | Local air cooling |  | [unitree.com](https://www.unitree.com/H2-X/) |

### Controls & Operation

| Spec | Value | Note | Source |
|---|---|---|---|
| Controller | Optional wireless manual controller: 2.4 GHz, up to 50 m line of sight, SNR ≥80 dB, approx. 5 h battery life |  | [unitree.com](https://www.unitree.com/H2-X/) |

### Audio, Lights & HMI

| Spec | Value | Note | Source |
|---|---|---|---|
| Speaker | High-power speaker; built-in stereo speakers |  | [unitree.com](https://www.unitree.com/H2-X/) |
| Head LED display | LED matrix; custom patterns and video |  | [unitree.com](https://www.unitree.com/H2-X/) |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Product list | Charger; body charging adapter; smart quick-release battery; manual controller |  | [unitree.com](https://www.unitree.com/H2-X/) |
| Price | 25,400 USD | H2-X list price, tax and shipping excluded; EDU by quote | [unitree.com](https://www.unitree.com/H2-X/) |

### Support & warranty

| Spec | Value | Note | Source |
|---|---|---|---|
| Warranty period | 8 months (H2-X); 12 months (H2-X EDU) |  | [unitree.com](https://www.unitree.com/H2-X/) |
| Warranty scope | Defects under normal use; excludes misuse, unauthorised modification or disassembly, non-original parts, water or dust ingress, falls and developer-mode programs (Unitree after-sales terms) |  | [unitree.com](https://www.unitree.com/terms/) |
| Service model | Ship-in after-sales service: send the product to Unitree, which tests it and repairs or replaces parts; online repair requests via the Unitree service console |  | [unitree.com](https://www.unitree.com/terms/) |

## Documents

- [Unitree H2-X product page (EN)](https://www.unitree.com/H2-X/)
- [Unitree H2-X product page (CN)](https://www.unitree.com/cn/H2-X)
- [Science and Technology Daily: Humanoid Robot with Kung Fu Skills Unveiled (2026-12-15)](https://www.stdaily.com/web/English/2026-12/15/content_629613.html)

## Notes

Maker page: 1725x455x245 mm standing, 65+ kg with battery (varies by configuration), 31 DoF (6 per leg, 7 per arm, 3 waist, 2 head), 300 N.m leg / 150 N.m arm peak joint torque, arm payload peak ~15 kg and rated ~7 kg, dual 20 Ah (1.152 kWh) hot-swappable batteries. Battery life ~8 h static and ~4 h continuous walking; runtime_h records the walking figure. Unitree's promotional 'Kung Fu Legend Guardian' video (Oct 2026) was re-reported by Chinese press on 15 Dec 2026. Price US$25,400 for H2-X; EDU by quote.

## Sources

- Official page: [unitree.com](https://www.unitree.com/H2-X/)
- [unitree.com](https://www.unitree.com/cn/H2-X)
- [stdaily.com](https://www.stdaily.com/web/English/2026-12/15/content_629613.html)
- [github.com](https://github.com/unitreerobotics/unitree_sdk2)
- [unitree.com](https://www.unitree.com/terms/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-26). Source repository: https://github.com/htcrefactor/robot-catalog*
