# Vulcan Robotics Sourccey

> Open-source developer mobile manipulator: a four-mecanum-wheel base with two 6-DoF arms for teleoperation, data capture and imitation learning.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=vulcan-robotics-sourccey
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/vulcan-robotics-sourccey.json
- Category: Mobile platform
- Locomotion: Wheeled
- Manufacturer: Vulcan Robotics
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Width | 414 mm |
| Wheel diameter | 96 mm |
| Wheels | 4 |
| Released | 2026 |
| Status | Commercial |
| SDK | yes |
| SDK name | LeRobot-Vulcan |
| Compute | Raspberry Pi 5 |
| Sensors | 2 head cameras, 2 wrist cameras, 360° 2D LiDAR |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Full spec sheet

24 values from 3 documents, checked against maker sources on 2026-12-31.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Model | Sourccey |  | [sourccey.com](https://sourccey.com/specs) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Wheel diameter | 96 mm |  | [sourccey.com](https://sourccey.com/specs) |
| Footprint diameter | 414 mm |  | [sourccey.com](https://sourccey.com/specs) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Drive type | Four mecanum wheels | Strafing capable | [sourccey.com](https://sourccey.com/specs) |
| Wheel count | 4 |  | [sourccey.com](https://sourccey.com/specs) |
| Wheel max speed | 60 rpm | 12 kg-cm torque per wheel; open-loop PWM, no encoders | [sourccey.com](https://sourccey.com/specs) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Battery chemistry | LiFePO4 | approx 5000 cycles | [sourccey.com](https://sourccey.com/specs) |
| Battery voltage | 12 V |  | [sourccey.com](https://sourccey.com/specs) |
| Battery capacity | 10 Ah |  | [sourccey.com](https://sourccey.com/specs) |
| Power consumption (max) | 128 W | typically under 100 W | [sourccey.com](https://sourccey.com/specs) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| Cameras | 4 | two head cameras (20° down, 15° outward) and one per wrist | [sourccey.com](https://sourccey.com/specs) |
| Camera model | Innomaker U20CAM-720p, USB 2.0 |  | [sourccey.com](https://sourccey.com/specs) |
| Camera FOV | 120 ° | diagonal, per camera | [sourccey.com](https://sourccey.com/specs) |
| Camera frame rate | 30 fps |  | [sourccey.com](https://sourccey.com/specs) |
| LiDAR | 360° 2D LiDAR |  | [sourccey.com](https://sourccey.com/specs) |
| LiDAR range | 12 m | white objects, 70% reflectivity | [sourccey.com](https://sourccey.com/specs) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| Main processor | Raspberry Pi 5 |  | [sourccey.com](https://sourccey.com/specs) |
| Software stack | Vulcan Studio and LeRobot-Vulcan; open-source hardware, electrical and software |  | [sourccey.com](https://sourccey.com/specs) |

### Connectivity & Interfaces

| Spec | Value | Note | Source |
|---|---|---|---|
| Networking | Local Wi-Fi or direct-to-Pi access point |  | [sourccey.com](https://sourccey.com/specs) |

### Manipulation

| Spec | Value | Note | Source |
|---|---|---|---|
| DoF per arm | 6 | including the gripper | [sourccey.com](https://sourccey.com/specs) |
| End effector | Single actuated gripper, PLA structure with 5% TPE pad |  | [sourccey.com](https://sourccey.com/specs) |

### Actuation & Joints

| Spec | Value | Note | Source |
|---|---|---|---|
| Arm actuator | Feetech STS3215 and STS3250 smart serial servos |  | [sourccey.com](https://sourccey.com/specs) |

### Controls & Operation

| Spec | Value | Note | Source |
|---|---|---|---|
| On-robot display | 7-inch 1024x600 touchscreen |  | [sourccey.com](https://sourccey.com/specs) |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Price | 1,999 USD | first batch limited to 50 robots, shipping from Dec 2026 (maker home page) | [sourccey.com](https://sourccey.com/specs) |

## Documents

- [Sourccey Specifications](https://sourccey.com/specs)
- [Sourccey home](https://sourccey.com)
- [Sourccey FAQ](https://sourccey.com/faq)

## Sources

- Official page: [sourccey.com](https://sourccey.com)
- [sourccey.com](https://sourccey.com/specs)
- [sourccey.com](https://sourccey.com/faq)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-31). Source repository: https://github.com/htcrefactor/robot-catalog*
