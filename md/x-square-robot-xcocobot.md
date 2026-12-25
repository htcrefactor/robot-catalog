# X Square Robot XCOCOBOT

> Wheeled dual-arm service robot (Chinese name Yezai) for hotels, care homes, museums and serviced apartments, on a four-wheel-steer omnidirectional base with a lift and waist joint; first robot to run X Square's WALL-B model natively.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=x-square-robot-xcocobot
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/x-square-robot-xcocobot.json
- Category: Humanoid
- Locomotion: Wheeled
- Manufacturer: X Square Robot (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 550 mm |
| Width | 490 mm |
| Payload | 3 kg |
| Wheels | 4 |
| Released | 2026 |
| Status | Announced |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Environment & compliance

- Operating noise: 50 dB
- Maker wording: Maker states operating noise below 50 dB (launch release, 22 Dec 2026; product page is script-rendered).
- Maker source: [x2robot.com](https://x2robot.com/product/xcocobot)

Only ratings the maker states in its own datasheet, manual or product page are recorded here; a value the maker does not state is left out rather than inferred. Nothing is scored or ranked.

## Full spec sheet

18 values from 3 documents, checked against maker sources on 2026-12-23.

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Chassis width | 490 mm | Chassis 490 × 550 × 323 mm | [ithome.com](https://www.ithome.com/1/045/577.htm) |
| Chassis length | 550 mm | Chassis 490 × 550 × 323 mm | [ithome.com](https://www.ithome.com/1/045/577.htm) |
| Chassis height | 323 mm | Chassis 490 × 550 × 323 mm | [ithome.com](https://www.ithome.com/1/045/577.htm) |
| Footprint | under 0.3 m² |  | [ithome.com](https://www.ithome.com/1/045/577.htm) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Drive wheels | 4 | Four-wheel drive, all wheels steer (omnidirectional, turns on the spot) | [ithome.com](https://www.ithome.com/1/045/577.htm) |

### Terrain & Navigation Limits

| Spec | Value | Note | Source |
|---|---|---|---|
| Threshold crossing height | 40 mm | Maximum floor threshold | [ithome.com](https://www.ithome.com/1/045/577.htm) |
| Narrowest door passed | 0.6 m | 60 cm narrow door | [ithome.com](https://www.ithome.com/1/045/577.htm) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Battery chemistry | LiFePO4 |  | [ithome.com](https://www.ithome.com/1/045/577.htm) |
| Nominal runtime | 240 min | Maker states "over 4 hours" nominal | [ithome.com](https://www.ithome.com/1/045/577.htm) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charging | Automatic return to charging pile |  | [ithome.com](https://www.ithome.com/1/045/577.htm) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| Embodied model | WALL-B (World Unified Model), with task agent and XR-Harness | Software stack stated by maker | [ithome.com](https://www.ithome.com/1/045/577.htm) |

### Manipulation

| Spec | Value | Note | Source |
|---|---|---|---|
| Payload per arm | 3 kg |  | [ithome.com](https://www.ithome.com/1/045/577.htm) |
| Payload, both arms together | 6 kg |  | [ithome.com](https://www.ithome.com/1/045/577.htm) |
| Maximum hand reach height | 1.8 m | Single hand, using lift, waist and arm | [ithome.com](https://www.ithome.com/1/045/577.htm) |
| End effector | G-type gripper (standard); TwinDEX 3F three-finger hand (optional) |  | [ithome.com](https://www.ithome.com/1/045/577.htm) |
| Optional hand DoF | 9 | TwinDEX 3F, per hand | [ithome.com](https://www.ithome.com/1/045/577.htm) |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Operating noise | below 50 dBA | Maker states "below 50 dB" | [ithome.com](https://www.ithome.com/1/045/577.htm) |
| Safety features | Arm force limiting; self-collision detection; arm and waist brakes lock joints on power loss |  | [ithome.com](https://www.ithome.com/1/045/577.htm) |

## Documents

- [X Square Robot product page, XCOCOBOT (script-rendered)](https://x2robot.com/product/xcocobot)
- [IT Home: 自变量发布新一代通用服务机器人“椰仔” (maker launch release, 2026-12-22)](https://www.ithome.com/1/045/577.htm)
- [Humanoids Daily: X Square unveils XCOCOBOT (2026-12-22)](https://www.humanoidsdaily.com/news/x-square-xcocobot-wheeled-service-robot-ces-2027)

## Notes

Unveiled 2026-12-22 (CES 2027 debut, 6-9 Jan, booth 40017 South Hall 3). The maker lists XCOCOBOT as a product at x2robot.com/product/xcocobot (page is script-rendered); the figures below come from the maker's 22 Dec launch release as reproduced by IT Home. Chassis 490 x 550 x 323 mm; 3 kg per arm, 6 kg both arms; maximum hand reach height 1.8 m; passes 60 cm doors, crosses 4 cm thresholds; nominal runtime over 4 h (LiFePO4); noise below 50 dB. Standard G-type gripper, optional TwinDEX 3F three-finger hand (9 DoF per hand). No price or delivery date.

## Sources

- Official page: [x2robot.com](https://x2robot.com/product/xcocobot)
- [ithome.com](https://www.ithome.com/1/045/577.htm)
- [humanoidsdaily.com](https://www.humanoidsdaily.com/news/x-square-xcocobot-wheeled-service-robot-ces-2027)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-26). Source repository: https://github.com/htcrefactor/robot-catalog*
