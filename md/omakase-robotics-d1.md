# Omakase Robotics D1

> Compact dual-arm wheeled humanoid assembled in Japan for guidance, light transport and reception in hospitals, care homes and factories.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=omakase-robotics-d1
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/omakase-robotics-d1.json
- Category: Humanoid
- Locomotion: Wheeled
- Manufacturer: Omakase Robotics (Japan)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 555 mm |
| Width | 480 mm |
| Height | 1,293 mm |
| Weight | 110 kg |
| Payload | 5 kg |
| Max speed | 1.2 m/s (4.3 km/h) |
| Wheels | 6 |
| Degrees of freedom | 21 |
| Runtime | 8 h |
| Battery | 2,688 Wh |
| Released | 2026 |
| Status | Commercial |
| Sensors | LiDAR x2 (base), Depth camera x2 (head, base), Fisheye RGB x2, Wrist wide-angle RGB x2, Joint torque sensors (arms) |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Full spec sheet

34 values from 2 documents, checked against maker sources on 2027-01-02.

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Height (lowest) | 1,293 mm | Upper body lowered | [22robotics.com](https://22robotics.com/en) |
| Height (highest) | 1,593 mm | Upper body raised by 300 mm | [22robotics.com](https://22robotics.com/en) |
| Total weight | 110 kg |  | [22robotics.com](https://22robotics.com/en) |
| Arm length | 615 mm | Shoulder to wrist | [22robotics.com](https://22robotics.com/en) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Degrees of freedom | 21 | Neck 2, arms 7×2, grippers 1×2, lift 1, mobile base 2 | [22robotics.com](https://22robotics.com/en) |
| Drive system | Differential two-wheel drive with 4 auxiliary wheels |  | [22robotics.com](https://22robotics.com/en) |
| Wheel count | 6 |  | [22robotics.com](https://22robotics.com/en) |
| Maximum speed | 1.2 m/s | Page prints "≈1.2/s" | [22robotics.com](https://22robotics.com/en) |
| Positioning accuracy | ±50 mm | Page states ±5 cm | [22robotics.com](https://22robotics.com/en) |

### Terrain & Navigation Limits

| Spec | Value | Note | Source |
|---|---|---|---|
| Minimum clearance width | 650 mm | ≈65 cm | [22robotics.com](https://22robotics.com/en) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Typical operating time | 480 min | 8 hours | [22robotics.com](https://22robotics.com/en) |
| Battery capacity | 2,688 Wh | Derived: 48 V × 56 Ah | [22robotics.com](https://22robotics.com/en) |
| Battery voltage | 48 V |  | [22robotics.com](https://22robotics.com/en) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charging time to 80% | 4–5 h |  | [22robotics.com](https://22robotics.com/en) |
| Charging method | Automatic + manual |  | [22robotics.com](https://22robotics.com/en) |
| Input power | 100–240 V AC |  | [22robotics.com](https://22robotics.com/en) |

### Environment & Protection

| Spec | Value | Note | Source |
|---|---|---|---|
| Operating temperature | 0 to 40 °C |  | [22robotics.com](https://22robotics.com/en) |
| Operating humidity | 0 to 70 % RH |  | [22robotics.com](https://22robotics.com/en) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| LiDAR count | 2 | Mounted on the cart | [22robotics.com](https://22robotics.com/en) |
| Depth cameras | 2 | Head and dolly | [22robotics.com](https://22robotics.com/en) |
| RGB cameras | Fisheye ×2 (front and rear of body), wide-angle ×2 (left and right wrists) |  | [22robotics.com](https://22robotics.com/en) |
| Microphone array | Directional microphone |  | [22robotics.com](https://22robotics.com/en) |
| Ultrasonic sensors | 3 | Cart | [22robotics.com](https://22robotics.com/en) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| Controller | NVIDIA Jetson |  | [22robotics.com](https://22robotics.com/en) |
| OS | Ubuntu 22.04 |  | [22robotics.com](https://22robotics.com/en) |
| SDK | Consultation required |  | [22robotics.com](https://22robotics.com/en) |

### Connectivity & Interfaces

| Spec | Value | Note | Source |
|---|---|---|---|
| Wireless | Wi-Fi 2.4 / 5 GHz |  | [22robotics.com](https://22robotics.com/en) |
| Interfaces | USB 3.0 / Ethernet / HDMI |  | [22robotics.com](https://22robotics.com/en) |

### Payload & Mounting

| Spec | Value | Note | Source |
|---|---|---|---|
| Lifting stroke | 300 mm |  | [22robotics.com](https://22robotics.com/en) |

### Manipulation

| Spec | Value | Note | Source |
|---|---|---|---|
| Arm payload (single arm) | 5 kg | Rated | [22robotics.com](https://22robotics.com/en) |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Safety mechanism | Emergency stop button / circuit breaker |  | [22robotics.com](https://22robotics.com/en) |
| Joint torque sensing | Torque sensors on all 7 arm joints, with a brake on each joint |  | [22robotics.com](https://22robotics.com/en) |

### Audio, Lights & HMI

| Spec | Value | Note | Source |
|---|---|---|---|
| Speaker | 5 W |  | [22robotics.com](https://22robotics.com/en) |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Hardware price (from) | 5,000,000 JPY | Per unit, from; OS/support from JPY 200,000 per month per device | [22robotics.com](https://22robotics.com/en) |

## Documents

- [22 Robotics D1 product page with full specs](https://22robotics.com/en)
- [22 Robotics launch press release (PR TIMES, 2027-01-01)](https://prtimes.jp/main/html/rd/p/000000001.000197319.html)

## Notes

Maker is ZEALS Co., Ltd. (Omakase Robotics), Tokyo. Wheeled semi-humanoid (6-wheel, 2WD base), not legged. Height adjustable 1293–1593 mm (min used). Price JPY 5M + monthly OS/support fees. 2027-01-01: ZEALS' robotics business was taken over by 22 Robotics, Inc. (Urayasu, Chiba; Maihama Factory), which now sells D1 at 22robotics.com; shipping since 2026-10-01. Maker page: 129.3–159.3 cm height, 110 kg, 8 h typical runtime, 48 V / 56 Ah battery (2,688 Wh derived as V×Ah), 21 DoF, 1.2 m/s.

## Sources

- Official page: [omakaserobotics.ai](https://omakaserobotics.ai/en)
- [omakaserobotics.ai](https://omakaserobotics.ai/news/d1-launch-2026)
- [22robotics.com](https://22robotics.com/en)
- [prtimes.jp](https://prtimes.jp/main/html/rd/p/000000001.000197319.html)

Listed by these directories (discovery only, never used as a spec source):

- [embodied.guide](https://embodied.guide/robots/omakase-robotics-d1/)

---

*Robot Catalog — generated from data/robots.json (last merged 2027-01-02). Source repository: https://github.com/htcrefactor/robot-catalog*
