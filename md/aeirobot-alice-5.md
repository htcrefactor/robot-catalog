# AeiROBOT ALICE 5

> Full-size bipedal humanoid from AeiROBOT with in-house linear actuators; 170 cm, about 50 kg, 43 DoF, URDF download published.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=aeirobot-alice-5
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/aeirobot-alice-5.json
- Category: Humanoid
- Locomotion: Legged
- Manufacturer: AeiROBOT (South Korea)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Height | 1,700 mm |
| Weight | 50 kg |
| Degrees of freedom | 43 |
| Released | 2026 |
| On-board compute | yes |
| Compute | NVIDIA Jetson Thor |
| Sensors | ZED 2i stereo camera, IMU, Load cells (8) |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Korean documentation and support

- Documentation languages (ISO 639-1): en, ko
- Documentation source: [arobot4all.com](https://www.arobot4all.com/)
- Documentation source: [eng.arobot4all.com](https://eng.arobot4all.com/)
- Korean support contact: [arobot4all.com](https://www.arobot4all.com/inquiry)

Only official maker pages, or the official Korean distributor the maker names, are recorded here: the ISO 639-1 languages of the official documentation, the distributor and the Korean support contact page. No distributor is rated, scored or ranked, and a value the maker does not state is left out.

## Full spec sheet

14 values from 1 document, checked against maker sources on 2026-12-18.

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Height (standing) | 170 cm |  | [arobot4all.com](http://www.arobot4all.com/51) |
| Weight | 50 kg | "about 50 kg" (English Basic specs); Korean header says 50kg | [arobot4all.com](http://www.arobot4all.com/51) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Total degrees of freedom | 43 |  | [arobot4all.com](http://www.arobot4all.com/51) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| Camera | ZED 2i stereo camera (1x) |  | [arobot4all.com](http://www.arobot4all.com/51) |
| IMU | 1x IMU | English block; Korean header lists IMU too | [arobot4all.com](http://www.arobot4all.com/51) |
| 6-axis force sensors | 8x load cell | English block; Korean header block instead lists an FSR sensor and depth cam | [arobot4all.com](http://www.arobot4all.com/51) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| Chipset | NVIDIA Jetson Thor | English "Basic specs" block | [arobot4all.com](http://www.arobot4all.com/51) |
| Chipset | NVIDIA Jetson Orin NX on GENE-RAP6 module | Older Korean header block on the same page; conflicts with the Thor row | [arobot4all.com](http://www.arobot4all.com/51) |
| URDF & CAD | URDF download offered on the page |  | [arobot4all.com](http://www.arobot4all.com/51) |

### Manipulation

| Spec | Value | Note | Source |
|---|---|---|---|
| Hand DoF | 6 | Hand (6*2): 6 per hand | [arobot4all.com](http://www.arobot4all.com/51) |

### Actuation & Joints

| Spec | Value | Note | Source |
|---|---|---|---|
| Head DoF | 2 |  | [arobot4all.com](http://www.arobot4all.com/51) |
| Waist DoF | 3 |  | [arobot4all.com](http://www.arobot4all.com/51) |
| DoF per arm | 7 | Arm (7*2) | [arobot4all.com](http://www.arobot4all.com/51) |
| DoF per leg | 6 | Leg (6*2) | [arobot4all.com](http://www.arobot4all.com/51) |

## Documents

- [AeiROBOT ALICE 5 product page (maker)](http://www.arobot4all.com/51)

## Notes

Added 2026-12-18 from the maker page (arobot4all.com/51), which carries two spec tables: the English "Basic specs" block lists Jetson THOR, 1x ZED 2i stereo camera, 1x IMU, 8x load cell; an older Korean header block lists Jetson Orin NX (GENE-RAP6) with FSR sensor, IMU, depth cam. Summary uses the English block; both kept as rows in the full specs. Shown at DMZ patrol trial coverage 2026-12-17 (Army field trial); maker gives no price or speed.

## Sources

- Official page: [arobot4all.com](http://www.arobot4all.com/51)
- [arobot4all.com](http://www.arobot4all.com/)
- [arobot4all.com](https://www.arobot4all.com/)
- [eng.arobot4all.com](https://eng.arobot4all.com/)
- [arobot4all.com](https://www.arobot4all.com/inquiry)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-22). Source repository: https://github.com/htcrefactor/robot-catalog*
