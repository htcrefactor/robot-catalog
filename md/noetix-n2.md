# Noetix Robotics N2

> Noetix's athletic compact humanoid N2: 1.14 m, 30 kg, 18 DoF and 3.2 m/s running, with a 5 kg payload and an educational EDU edition.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=noetix-n2
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/noetix-n2.json
- Category: Humanoid
- Locomotion: Legged
- Manufacturer: Noetix Robotics (China)
- Verification: official — checked against a maker source
- Data source: Maker sources (verified 2026-11-17)

## Core specs

| Field | Value |
|---|---|
| Height | 1,140 mm |
| Weight | 30 kg |
| Max speed | 3.2 m/s (11.5 km/h) |
| Degrees of freedom | 18 |
| Runtime | 2 h |
| Battery | 336 Wh |
| Status | Commercial |
| Price | Noetix publishes a CNY price for N2 in China; no USD list price |
| API | yes |
| SDK | yes |
| SDK languages | C++ |
| Simulation models | Isaac Sim |
| API access | open |
| On-board compute | RK3588S |
| Compute | 6 TOPS motion-control board; the EDU edition adds an NVIDIA Jetson Orin Nano Super (67 TOPS) |
| Sensors | Depth camera, IMU |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Full spec sheet

17 values from 1 document, checked against maker sources on 2026-11-13.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Form factor | compact | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/noetix-n2) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Height (standing) | 114 cm | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/noetix-n2) |
| Weight | 30 kg | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/noetix-n2) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Total degrees of freedom | 18 | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/noetix-n2) |
| Top speed | 3.5 m/s | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/noetix-n2) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Runtime per charge | 120 min | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/noetix-n2) |

### Manipulation

| Spec | Value | Note | Source |
|---|---|---|---|
| Hands | none | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/noetix-n2) |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Sales status | shipping-now | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/noetix-n2) |
| Who can buy | anyone | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/noetix-n2) |
| Price | 5,500 USD | list price (maker price); HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/noetix-n2) |
| Delivered price to US | 8,347 USD | before sales tax; route: estimate: import; HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/noetix-n2) |
| Delivered price to Germany | 6,615 EUR | incl. 19% VAT; route: estimate: import; HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/noetix-n2) |
| Route to US | reseller | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/noetix-n2) |
| Route to EU | reseller | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/noetix-n2) |
| Sellers listed | 3 | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/noetix-n2) |
| Documented uses | Demo / showpiece | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/noetix-n2) |

### Payload

| Spec | Value | Note | Source |
|---|---|---|---|
| Rated payload | 5 kg | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/noetix-n2) |

## Documents

- [HumanoidStore datasheet – Noetix Robotics N2 (CC BY 4.0)](https://humanoidstore.co/robots/noetix-n2)

## Notes

Noetix N2 page and brochure (checked 2026-11-17): 114 cm standing (118 x 47 x 29 cm in the brochure), 30 kg, 18 DoF for the whole body (6 per leg, 5 per arm, 1 waist), 5 kg maximum continuous-walking payload, 3.2 m/s top speed, 1-2 h on a 48 V 7 Ah quick-release pack (336 Wh computed as V x Ah), 150 N.m peak joint torque. Runtime is recorded as the published upper bound.

## Sources

- Official page: [noetixrobotics.com](https://www.noetixrobotics.com)
- [webuildhumanoids.com](https://webuildhumanoids.com/compare/noetix-bumi-vs-noetix-n2)
- [github.com](https://github.com/Noetix-Robotics/noetix_sdk_n2)
- [github.com](https://github.com/Noetix-Robotics/noetix_n2_gym)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-18). Source repository: https://github.com/htcrefactor/robot-catalog*
