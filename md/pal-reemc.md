# PAL Robotics REEM-C

> PAL's research biped REEM-C: 1.65 m, 80 kg, 68 DoF, walking up to 2.5 km/h and 3 h of autonomy, fully ROS based with 19-DoF underactuated hands.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=pal-reemc
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/pal-reemc.json
- Category: Humanoid
- Locomotion: Legged
- Manufacturer: PAL Robotics (Spain)
- Verification: official — checked against a maker source
- Data source: Maker sources (verified 2026-11-17)

## Core specs

| Field | Value |
|---|---|
| Width | 600 mm |
| Height | 1,650 mm |
| Weight | 80 kg |
| Payload | 10 kg |
| Max speed | 0.69 m/s (2.5 km/h) |
| Degrees of freedom | 68 |
| Runtime | 3 h |
| Battery | 1,225 Wh |
| Status | Commercial |
| Works offline | yes |
| Cloud required | no |
| Sensors | Stereo camera pair in the head, 6-axis F/T sensors at ankles and wrists, Laser range finder in each leg, Torque sensors in ankles and wrists |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Availability and where to buy

- Sold in (ISO 3166-1 alpha-2): ES, FR, IT
- Ordering: quote only
- Maker source: [pal-robotics.com](https://pal-robotics.com/contact/)

Only what the maker's own site states: the countries it names a sales or support channel in, how it takes orders, and the distributors it lists. A country the maker does not name is never filled in.

## Security and provenance

- Works offline: yes
- Cloud required: no
- Maker source: [docs.pal-robotics.com](https://docs.pal-robotics.com/edge/management/data-management)
- Checked: 2026-12-19
- Maker wording: PAL OS documentation (Data management, security, data privacy): out of the box PAL's robots do not rely on any cloud-based services and need no internet connection for most operations; some optional chat skills need internet. The same page states PAL does not consider its robots a hardened IT system and recommends network-level mitigations.

Only what the maker's own security or compliance page states. An empty value means the maker does not publish it, not that the robot is insecure; nothing here scores or ranks a robot, and the assembly country is never inferred from where the maker is headquartered.

## Full spec sheet

14 values from 1 document, checked against maker sources on 2026-11-13.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Form factor | full-size | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/pal-reemc) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Height (standing) | 165 cm | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/pal-reemc) |
| Weight | 80 kg | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/pal-reemc) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Total degrees of freedom | 68 | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/pal-reemc) |
| Top speed | 0.69 m/s | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/pal-reemc) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Runtime per charge | 180 min | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/pal-reemc) |

### Manipulation

| Spec | Value | Note | Source |
|---|---|---|---|
| Hands | fixed-grippers | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/pal-reemc) |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Sales status | shipping-now | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/pal-reemc) |
| Who can buy | research | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/pal-reemc) |
| Route to US | direct | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/pal-reemc) |
| Route to EU | direct | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/pal-reemc) |
| Sellers listed | 1 | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/pal-reemc) |
| Documented uses | Robotics R&D; Manipulation research | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/pal-reemc) |

### Payload

| Spec | Value | Note | Source |
|---|---|---|---|
| Rated payload | 1 kg | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/pal-reemc) |

## Documents

- [HumanoidStore datasheet – PAL Robotics REEM-C (CC BY 4.0)](https://humanoidstore.co/robots/pal-reemc)

## Notes

PAL's REEM-C page and datasheet (checked 2026-11-17): 165 cm, 60 cm wide, 80 kg, 68 DoF (6 per leg, 7 per arm, 19-DoF hands driven by 3 actuators, 2 waist, 2 neck), hand payload 1 kg with the arm stretched, walking speed up to 2.5 km/h, 3 h walking or 6 h standby on a 48 V 1,225 Wh lithium-ion pack, Linux/Ubuntu/ROS.

## Sources

- Official page: [pal-robotics.com](https://pal-robotics.com/robot/reem-c/)
- [pal-robotics.com](https://pal-robotics.com/wp-content/uploads/2024/05/Datasheet-REEMC.pdf)
- [pal-robotics.com](https://pal-robotics.com/contact/)
- [docs.pal-robotics.com](https://docs.pal-robotics.com/edge/management/data-management)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-20). Source repository: https://github.com/htcrefactor/robot-catalog*
