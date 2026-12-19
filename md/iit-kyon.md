# Istituto Italiano di Tecnologia (IIT) KYON

> Research prototype quadruped with two 5-DoF arms: each leg can take a steerable-wheel module or a foot; 30 kg back payload, 15 kg two-arm lift, 5 km/h on legs and 10 km/h on wheels.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=iit-kyon
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/iit-kyon.json
- Category: Wheel-legged
- Locomotion: Wheel-legged
- Manufacturer: Istituto Italiano di Tecnologia (IIT) (Italy)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Height | 800 mm |
| Weight | 95 kg |
| Payload | 30 kg |
| Max speed | 2.78 m/s (10.0 km/h) |
| Wheel diameter | 200 mm |
| Wheels | 4 |
| Released | 2026 |
| Status | Research |
| Sensors | LiDAR |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Full spec sheet

19 values from 3 documents, checked against maker sources on 2026-12-15.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Manufacturer | Istituto Italiano di Tecnologia (IIT), Humanoids & Human Centered Mechatronics unit |  | [opentalk.iit.it](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Weight | 95 kg | full wheeled configuration, press release | [opentalk.iit.it](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/) |
| Weight | 90 kg | wheeled configuration, design paper | [arxiv.org](https://arxiv.org/abs/2606.30243) |
| Overall height | 800 mm | standing, full wheeled configuration | [opentalk.iit.it](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/) |
| Single-arm length | 900 mm | each arm including gripper | [opentalk.iit.it](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/) |
| Wheel diameter | 200 mm |  | [opentalk.iit.it](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Top speed | 1.39 m/s | 5 km/h on foot, converted | [opentalk.iit.it](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/) |
| Top speed (wheels) | 2.78 m/s | 10 km/h, converted | [opentalk.iit.it](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/) |
| Leg configuration | Lower leg swaps between foot and steerable-wheel module; knees bend inward or outward |  | [opentalk.iit.it](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Runtime per charge | 2–4 h | depends on use; battery module on the back | [opentalk.iit.it](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| LiDAR | LiDAR for mapping, localisation and navigation |  | [opentalk.iit.it](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/) |

### Payload & Mounting

| Spec | Value | Note | Source |
|---|---|---|---|
| Payload on back | 30 kg | lab maximum; 10 kg carried in outdoor field test | [opentalk.iit.it](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/) |

### Manipulation

| Spec | Value | Note | Source |
|---|---|---|---|
| Dexterous hand | Single-DoF torque-controlled gripper | wrist accepts a gripper or other tool | [arxiv.org](https://arxiv.org/abs/2606.30243) |
| Arm payload | 15 kg | lifted a 15 kg barbell from the floor to 1.2 m in the lab | [opentalk.iit.it](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/) |
| Placing height | 1.6 m | objects picked from the floor and placed at 1.6 m | [opentalk.iit.it](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/) |

### Actuation & Joints

| Spec | Value | Note | Source |
|---|---|---|---|
| Number of legs | 4 |  | [opentalk.iit.it](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/) |
| DoF per leg | 5 | 3 leg joints + wheel rotation and steering when the wheel module is fitted | [opentalk.iit.it](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/) |
| DoF per arm | 5 |  | [opentalk.iit.it](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/) |

### Controls & Operation

| Spec | Value | Note | Source |
|---|---|---|---|
| Teleoperation | Remote operation via handheld/phone HMI; semi-autonomous and autonomous modes in development |  | [opentalk.iit.it](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/) |

## Documents

- [IIT press release: Kyon (14 Dec 2026)](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/)
- [EurekAlert copy of the press release](https://www.eurekalert.org/news-releases/1155760)
- [KYON: Semi-Modular Wheel-Legged Quadruped With Agile Bimanual Capability (arXiv 2606.30243)](https://arxiv.org/abs/2606.30243)

## Notes

Press release 14 Dec 2026 (field tests Nov 2026); design paper on arXiv 2606.30243 (June 2026). Weight 95 kg / 80 cm in full wheeled configuration per the IIT press release; the paper states 90 kg for the wheeled configuration. Teleoperated; autonomy in development. Prototype, not on sale. Speed 10 km/h on wheels converted to 2.78 m/s.

## Sources

- Official page: [opentalk.iit.it](https://opentalk.iit.it/en/kyon-the-italian-institute-of-technologys-new-modular-quadruped-robot-for-emergency-response/)
- [eurekalert.org](https://www.eurekalert.org/news-releases/1155760)
- [arxiv.org](https://arxiv.org/abs/2606.30243)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-20). Source repository: https://github.com/htcrefactor/robot-catalog*
