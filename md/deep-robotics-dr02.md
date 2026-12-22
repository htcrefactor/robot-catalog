# DEEP Robotics DR02

> DEEP Robotics' IP66 all-weather industrial humanoid for power-station inspection, emergency response and security patrols, sold in DR02 and DR02 Pro configurations.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=deep-robotics-dr02
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/deep-robotics-dr02.json
- Category: Humanoid
- Locomotion: Legged
- Manufacturer: DEEP Robotics (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 400 mm |
| Width | 558 mm |
| Height | 1,800 mm |
| Weight | 78 kg |
| Payload | 10 kg |
| Max speed | 4 m/s (14.4 km/h) |
| Degrees of freedom | 21 |
| Runtime | 3 h |
| Battery | 1,440 Wh |
| IP rating | IP66 |
| Status | Commercial |
| API | yes |
| SDK | yes |
| ROS | yes |
| ROS 2 | yes |
| ROS distributions | humble, jazzy |
| SDK languages | C++ |
| Simulation models | URDF, MJCF, USD |
| API access | open |
| On-board compute | yes |
| Compute | Octa-core 64-bit industrial processor plus NVIDIA AGX Orin (275 TOPS), AGX Thor (2,070 TOPS) optional |
| Sensors | LiDAR, 3 depth cameras, Wide-angle camera, Microphone array |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Official downloads

- urdf · en — [DR02 URDF (deep_robotics_model)](https://github.com/DeepRoboticsLab/deep_robotics_model/blob/main/DR02/urdf/standard/DR02-std.urdf)
- mjcf · en — [DR02 MJCF model (deep_robotics_model)](https://github.com/DeepRoboticsLab/deep_robotics_model/blob/main/DR02/mjcf/standard/DR02_std.xml)
- other · en — [DR02 USD asset (deep_robotics_model)](https://github.com/DeepRoboticsLab/deep_robotics_model/blob/main/DR02/usd/standard/DR02-std.usd)
- sdk · en — [DEEP Robotics SDK (sdk_deploy)](https://github.com/DeepRoboticsLab/sdk_deploy)

Only documents the maker publishes on its own site, documentation site or repository are listed here. A mirror, reseller or community copy is never linked, and a robot whose maker publishes none has no list rather than a guessed link.

## Full spec sheet

12 values from 1 document, checked against maker sources on 2026-11-13.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Form factor | full-size | HumanoidStore open data (CC BY 4.0), checked 2026-09 | [humanoidstore.co](https://humanoidstore.co/robots/deep-robotics-dr02) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Height (standing) | 175 cm | HumanoidStore open data (CC BY 4.0), checked 2026-09 | [humanoidstore.co](https://humanoidstore.co/robots/deep-robotics-dr02) |
| Weight | 65 kg | HumanoidStore open data (CC BY 4.0), checked 2026-09 | [humanoidstore.co](https://humanoidstore.co/robots/deep-robotics-dr02) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Total degrees of freedom | 31 | HumanoidStore open data (CC BY 4.0), checked 2026-09 | [humanoidstore.co](https://humanoidstore.co/robots/deep-robotics-dr02) |
| Top speed | 4 m/s | HumanoidStore open data (CC BY 4.0), checked 2026-09 | [humanoidstore.co](https://humanoidstore.co/robots/deep-robotics-dr02) |

### Manipulation

| Spec | Value | Note | Source |
|---|---|---|---|
| Hands | included | HumanoidStore open data (CC BY 4.0), checked 2026-09 | [humanoidstore.co](https://humanoidstore.co/robots/deep-robotics-dr02) |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Sales status | announced | HumanoidStore open data (CC BY 4.0), checked 2026-09 | [humanoidstore.co](https://humanoidstore.co/robots/deep-robotics-dr02) |
| Who can buy | business | HumanoidStore open data (CC BY 4.0), checked 2026-09 | [humanoidstore.co](https://humanoidstore.co/robots/deep-robotics-dr02) |
| Route to US | unclear | HumanoidStore open data (CC BY 4.0), checked 2026-09 | [humanoidstore.co](https://humanoidstore.co/robots/deep-robotics-dr02) |
| Route to EU | unclear | HumanoidStore open data (CC BY 4.0), checked 2026-09 | [humanoidstore.co](https://humanoidstore.co/robots/deep-robotics-dr02) |
| Sellers listed | 0 | HumanoidStore open data (CC BY 4.0), checked 2026-09 | [humanoidstore.co](https://humanoidstore.co/robots/deep-robotics-dr02) |

### Payload

| Spec | Value | Note | Source |
|---|---|---|---|
| Rated payload | 20 kg | HumanoidStore open data (CC BY 4.0), checked 2026-09 | [humanoidstore.co](https://humanoidstore.co/robots/deep-robotics-dr02) |

## Documents

- [HumanoidStore datasheet – DEEP Robotics DR02 (CC BY 4.0)](https://humanoidstore.co/robots/deep-robotics-dr02)

## Notes

Maker product page (deeprobotics.cn/en/products/detail/5.html): standing size approx 1800 x 558 x 400 mm, 68 kg as DR02 and 78 kg as DR02 Pro (recorded the Pro, 31-DoF configuration: 6 per leg, 7 per arm, 3 waist, 2 head), 10 kg continuous payload, unloaded runtime ~3 h and loaded ~2.5 h with ~2.5 h charging, 68 cm arms, walking speed 1.5 m/s with a lab top speed of 4 m/s, 25 cm stairs, 40 cm step, 20 deg slope, IP66, -20 to 55 C, octa-core industrial processor with a 275 TOPS NVIDIA AGX Orin (AGX Thor 2,070 TOPS optional), LiDAR, 3 depth cameras, wide-angle camera, mic array and speaker, 72 V external power. Battery 20 Ah at 72 V = 1440 Wh per the maker datasheet PDF. The datasheet states a 175 cm standing height and 175/65 kg or 175/75 kg while the web page says ~1800 mm and 68/78 kg - both are maker documents, the web page values are recorded and the datasheet values noted here.

## Sources

- Official page: [deeprobotics.cn](https://www.deeprobotics.cn/en/products/detail/5.html) · [archived copy](https://web.archive.org/web/20261210082935/https://www.deeprobotics.cn/en/products/detail/5.html)
- [deep-website.oss-cn-hangzhou.aliyuncs.com](https://deep-website.oss-cn-hangzhou.aliyuncs.com/app/DR02%E5%8D%95%E9%A1%B5202602-%E8%8B%B1%E6%96%87.pdf) · [archived copy](https://web.archive.org/web/20260709225349/https://deep-website.oss-cn-hangzhou.aliyuncs.com/app/DR02%E5%8D%95%E9%A1%B5202602-%E8%8B%B1%E6%96%87.pdf)
- [deeprobotics.us](https://www.deeprobotics.us/products/dr02/)
- [deeprobotics.cn](https://www.deeprobotics.cn/index.php/products/detail/5.html) · [archived copy](https://web.archive.org/web/20261113224345/https://www.deeprobotics.cn/index.php/products/detail/5.html)
- [deep-website.oss-cn-hangzhou.aliyuncs.com](https://deep-website.oss-cn-hangzhou.aliyuncs.com/app/DR02%E5%8D%95%E9%A1%B5202602-%E4%B8%AD%E6%96%87.pdf) · [archived copy](https://web.archive.org/web/20260422091220/https://deep-website.oss-cn-hangzhou.aliyuncs.com/app/DR02%E5%8D%95%E9%A1%B5202602-%E4%B8%AD%E6%96%87.pdf)
- [humanoidstore.co](https://humanoidstore.co/robots/deep-robotics-dr02)
- [github.com](https://github.com/DeepRoboticsLab/deep_robotics_model/blob/main/DR02/urdf/standard/DR02-std.urdf)
- [github.com](https://github.com/DeepRoboticsLab/deep_robotics_model/blob/main/DR02/mjcf/standard/DR02_std.xml)
- [github.com](https://github.com/DeepRoboticsLab/deep_robotics_model/blob/main/DR02/usd/standard/DR02-std.usd)
- [github.com](https://github.com/DeepRoboticsLab/sdk_deploy)
- [github.com](https://github.com/DeepRoboticsLab/deep-robotics-sdk2)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-22). Source repository: https://github.com/htcrefactor/robot-catalog*
