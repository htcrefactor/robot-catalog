# AeiROBOT ALICE M2

> Wheeled mobile humanoid for factories: height-adjustable 130-180 cm, 170 kg, 27 DoF with 7-DoF arms and grippers, 2 drive + 2 steering wheels and a caster.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=aeirobot-alice-m2
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/aeirobot-alice-m2.json
- Category: Humanoid
- Locomotion: Wheeled
- Manufacturer: AeiROBOT (South Korea)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Height | 1,800 mm |
| Weight | 170 kg |
| Degrees of freedom | 27 |
| Released | 2026 |
| On-board compute | yes |
| Compute | NVIDIA Jetson Thor |
| Sensors | 2x IR depth camera, 2x 2D LiDAR, 2x 3D LiDAR, 4x ToF distance sensor, IMU, Mobile-base encoders (5), Speaker, Microphone |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Korean documentation and support

- Documentation languages (ISO 639-1): en, ko
- Documentation source: [arobot4all.com](https://www.arobot4all.com/)
- Documentation source: [eng.arobot4all.com](https://eng.arobot4all.com/)
- Korean support contact: [arobot4all.com](https://www.arobot4all.com/inquiry)

Only official maker pages, or the official Korean distributor the maker names, are recorded here: the ISO 639-1 languages of the official documentation, the distributor and the Korean support contact page. No distributor is rated, scored or ranked, and a value the maker does not state is left out.

## Full spec sheet

13 values from 1 document, checked against maker sources on 2026-12-18.

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Head height adjustment | 130-180 cm |  | [arobot4all.com](http://www.arobot4all.com/50) |
| Weight | 170 kg |  | [arobot4all.com](http://www.arobot4all.com/50) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Total degrees of freedom | 27 |  | [arobot4all.com](http://www.arobot4all.com/50) |
| Drive | 2 drive wheels, 2 steering wheels, 1 caster wheel | Listed under DoF: Driving Wheel (2), Steering Wheel (2), Caster Wheel (1) | [arobot4all.com](http://www.arobot4all.com/50) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| 3D depth sensor | IR depth camera (2x) |  | [arobot4all.com](http://www.arobot4all.com/50) |
| LiDAR | 2x 2D LiDAR; 2x 3D LiDAR |  | [arobot4all.com](http://www.arobot4all.com/50) |
| ToF sensor | 4x ToF distance sensor |  | [arobot4all.com](http://www.arobot4all.com/50) |
| IMU | 1x IMU |  | [arobot4all.com](http://www.arobot4all.com/50) |
| Feedback | 5x mobile-base encoder |  | [arobot4all.com](http://www.arobot4all.com/50) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| Chipset | NVIDIA Jetson Thor |  | [arobot4all.com](http://www.arobot4all.com/50) |

### Actuation & Joints

| Spec | Value | Note | Source |
|---|---|---|---|
| Head DoF | 2 |  | [arobot4all.com](http://www.arobot4all.com/50) |
| Waist DoF | 4 |  | [arobot4all.com](http://www.arobot4all.com/50) |
| DoF per arm | 7 | Arm (7*2) | [arobot4all.com](http://www.arobot4all.com/50) |

## Documents

- [AeiROBOT ALICE M2 product page (maker)](http://www.arobot4all.com/50)

## Notes

Added 2026-12-18 from the maker page (arobot4all.com/50). Height is adjustable 130-180 cm (height_mm records the maximum). The page lists Computing Module NVIDIA Jetson Thor in its Basic specs block; an older header block shows "2x IR Depth Camera" in the compute slot, treated as a layout slip. DoF 27 = head 2, waist 4, arm 7x2, gripper 2, drive wheel 2, steering wheel 2, caster 1 as the maker lists it.

## Sources

- Official page: [arobot4all.com](http://www.arobot4all.com/50)
- [arobot4all.com](http://www.arobot4all.com/)
- [arobot4all.com](https://www.arobot4all.com/)
- [eng.arobot4all.com](https://eng.arobot4all.com/)
- [arobot4all.com](https://www.arobot4all.com/inquiry)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-22). Source repository: https://github.com/htcrefactor/robot-catalog*
