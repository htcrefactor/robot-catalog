# LimX Dynamics TRON 1

> Multi-modal biped research robot with swappable point-foot, sole and wheeled feet for RL and embodied-AI research; ≤3 m/s in wheeled mode, open SDK with Isaac/MuJoCo/Gazebo support.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=limx-dynamics-tron-1
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/limx-dynamics-tron-1.json
- Category: Wheel-legged
- Locomotion: Wheel-legged
- Manufacturer: LimX Dynamics (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 392 mm |
| Width | 420 mm |
| Height | 845 mm |
| Weight | 20 kg |
| Payload | 10 kg |
| Max speed | 3 m/s (10.8 km/h) |
| Wheels | 2 |
| Max slope | 30 ° |
| Max step height | 200 mm |
| Runtime | 2 h |
| Released | 2024 |
| Status | Commercial |
| SDK | yes |
| On-board compute | yes |
| Compute | 12th Gen Intel Core i3 / 16GB / 512GB |
| Sensors | IMU, RGBD camera (optional) |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Battery and charging

- Battery chemistry: Li-ion (ternary)
- Swappable battery: yes
- Full charge time: 90 min

Only battery and charging values the maker states are recorded here. Capacity is in Wh, full charge time in minutes (upper bound of a stated range), and a value the maker does not state is left out rather than estimated. Nothing is scored or ranked.

## Full spec sheet

52 values from 2 documents, checked against maker sources on 2026-11-04.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Variants | TRON 1 Standard Edition; TRON 1 EDU Edition |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Manufacturer address | 15th Floor, Building E, Nanshan I Valley, Shenzhen, China |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Length | ≤392 mm |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Width | ≤420 mm |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Height | ≤845 mm |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Material | Aluminium alloy + industrial plastic |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Net weight | ≤20 kg |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Load capacity | ≤10 kg |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Motion speed (wheeled) | ≤3 m/s | wheeled foot | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Motion speed (point foot) | <1 m/s | point foot | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Motion speed (sole) | <1 m/s | sole foot | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Foot ends | Point-foot; sole; wheeled (quick swap) |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |

### Terrain & Navigation Limits

| Spec | Value | Note | Source |
|---|---|---|---|
| Maximum climbing angle | ≤30 ° | wheeled state | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Maximum obstacle height | ≤20 cm | wheeled state | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Battery supply voltage | 46.8 V |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Maximum battery power | 1,000 W |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Battery swapping | yes | quick battery swap | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Battery type | Ternary lithium |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Battery capacity | 4.5 Ah |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Battery range | ≤2 h |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charging methods | Battery charging; quick battery swap |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Charger | Battery charging dock |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Charging time | <1 h | 20%–80% | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Charging time | 1.5 h | to 100% | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |

### Environment & Protection

| Spec | Value | Note | Source |
|---|---|---|---|
| Operating environment | −5 to 40 °C | favourable weather conditions | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| RGBD camera | Optional | EDU option | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| IMU | Standard (provides IMU data) |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| CPU | 12th Gen Intel Core i3 |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Memory | 16 GB |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Storage | 512 GB |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Software upgrade | Supported |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| SDK | Fully open SDK; open lower-level interfaces; secondary development |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Developer tools | Data visualization; data recording & playback; joint control algorithm |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Simulation platforms | NVIDIA Isaac, MuJoCo, Gazebo |  | [limxdynamics.com](https://www.limxdynamics.com/pdf/Tron1_1_b803c2ea26.pdf) |
| Programming | Python full-process development; URDF provided |  | [limxdynamics.com](https://www.limxdynamics.com/pdf/Tron1_1_b803c2ea26.pdf) |
| Sim2Real | One-click Sim2Real deployment |  | [limxdynamics.com](https://www.limxdynamics.com/pdf/Tron1_1_b803c2ea26.pdf) |

### Connectivity & Interfaces

| Spec | Value | Note | Source |
|---|---|---|---|
| USB 3.0 | 1 port | USB-A 3.0 per brochure | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Gigabit Ethernet | 1 port |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Remote control range | 50 m |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |

### Payload & Mounting

| Spec | Value | Note | Source |
|---|---|---|---|
| Peripheral power supply | 24 V |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Peripheral output power | 100 W | peak 200 W | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Peripheral mounting point | Peripheral expansion platform |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |

### Actuation & Joints

| Spec | Value | Note | Source |
|---|---|---|---|
| Actuator rated voltage | 48 V |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Actuator rated torque | 30 N·m |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Actuator peak torque | 60 N·m |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Actuator peak speed | 15 rad/s |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Emergency stop | Remote E-stop and on-body E-stop button |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |

### Controls & Operation

| Spec | Value | Note | Source |
|---|---|---|---|
| Remote controller | Handheld remote controller |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Point-foot functions | Four-directional movement, turning, stepping, squatting, height adjustment, ground clearance detection | point foot | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |
| Wheeled functions | Forward/backward, turning, in-place standing, squatting, height adjustment, fall recovery, ground clearance detection | wheeled foot | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |

### Audio, Lights & HMI

| Spec | Value | Note | Source |
|---|---|---|---|
| Status indicator light | Yes; battery indicator light |  | [limxdynamics.com](https://www.limxdynamics.com/pdf/Tron1_1_b803c2ea26.pdf) |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Optional accessories | Spare battery; roll cage; point-foot/wheeled/sole foot kits; arm, voice-interaction and sensor expansion kits |  | [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec) |

## Documents

- [LimX TRON 1 spec page (Std. / EDU)](https://www.limxdynamics.com/en/products/tron1/spec)
- [TRON1 product overview brochure (PDF)](https://www.limxdynamics.com/pdf/Tron1_1_b803c2ea26.pdf)

## Notes

LimX TRON 1 spec page (checked 2026-11-17): dimensions <=392 x 420 x 845 mm, net weight <=20 kg, payload 10 kg, speed 1 m/s point-foot / 1 m/s sole / 3 m/s wheeled, 30 deg climb, 20 cm obstacle, 2 h battery life, 4.5 Ah at 46.8 V (about 210.6 Wh, derived - the maker gives no Wh figure), 12th-gen Intel i3 / 16 GB / 512 GB computer, -5 to 40 C, RGBD camera optional, IMU standard. Degrees of freedom are not stated. Terrain (issue #166): wheeled state.

## Sources

- Official page: [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1/spec)
- [limxdynamics.com](https://www.limxdynamics.com/en/products/tron1)
- [limxdynamics.com](https://www.limxdynamics.com/en/tron1)
- [shop.limxdynamics.com](https://shop.limxdynamics.com/products/point-foot-pipedal-robot-for-reserach)
- [shop.limxdynamics.com](https://shop.limxdynamics.com/products/tron-1-edu)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-26). Source repository: https://github.com/htcrefactor/robot-catalog*
