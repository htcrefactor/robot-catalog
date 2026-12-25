# Booster Robotics K1

> Compact humanoid from Booster Robotics; shipping now, anyone can order.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=booster-k1
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/booster-k1.json
- Category: Humanoid
- Locomotion: Legged
- Manufacturer: Booster Robotics (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Height | 950 mm |
| Weight | 19.5 kg |
| Max speed | 1.1 m/s (4.0 km/h) |
| Degrees of freedom | 22 |
| Runtime | 1.17 h |
| Status | Commercial |
| API | yes |
| SDK | yes |
| ROS | yes |
| ROS 2 | yes |
| SDK languages | C++ |
| Simulation models | URDF, MJCF |
| API access | open |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Official downloads

- urdf · en — [K1 22-DoF URDF (booster_assets)](https://github.com/BoosterRobotics/booster_assets/blob/main/robots/K1/K1_22dof.urdf)
- mjcf · en — [K1 22-DoF MJCF model (booster_assets)](https://github.com/BoosterRobotics/booster_assets/blob/main/robots/K1/K1_22dof.xml)
- sdk · en — [Booster Robotics SDK (GitHub)](https://github.com/BoosterRobotics/booster_robotics_sdk)
- manual · en — [K1 product manual — specifications (docs.booster.tech)](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) · [archived copy](https://web.archive.org/web/20261108101639/https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications)

Only documents the maker publishes on its own site, documentation site or repository are listed here. A mirror, reseller or community copy is never linked, and a robot whose maker publishes none has no list rather than a guessed link.

## Support & warranty

- Warranty period: 3 months (Geek Edition); 1 year (Education, Professional); extended warranty available
- Maker source: [booster.tech](https://www.booster.tech/booster-k1) · [archived copy](https://web.archive.org/web/20260914015012/https://www.booster.tech/booster-k1)

Only what the maker states on its own page or document is recorded here: warranty period, what the warranty covers, service model, software-support policy and spare-part availability. A value the maker does not state is left out, and nothing is scored or ranked.

## Full spec sheet

36 values from 3 documents, checked against maker sources on 2026-11-14.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Form factor | compact | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/booster-k1) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Height (standing) | 95 cm | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/booster-k1) |
| Weight | 19.5 kg | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/booster-k1) |
| Height (standing) | 0.95 m |  | [docs.booster.tech](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) |
| Weight | 19.5 kg | approx. | [docs.booster.tech](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Total degrees of freedom | 22 | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/booster-k1) |
| Top speed | 0.4 m/s | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/booster-k1) |
| Total degrees of freedom | 22 |  | [docs.booster.tech](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) |
| Top speed | 1.1 m/s | manual spec table; conflicts with product-page "up to 2 m/s" and HumanoidStore 0.4 m/s | [docs.booster.tech](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) |
| Top speed | 2 m/s | marketing page "up to 2 m/s" | [booster.tech](https://www.booster.tech/booster-k1?utm=google) |
| Maximum turning speed | 1.5 rad/s |  | [docs.booster.tech](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Runtime per charge | 30 min | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/booster-k1) |
| Battery capacity | 5 Ah | Education/Professional; Geek 2 Ah | [docs.booster.tech](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) |
| Battery capacity | 2 Ah | Geek edition | [docs.booster.tech](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) |
| Runtime per charge | 70 min | Education/Professional at 1.1 m/s; Geek 20 min; conflicts with HumanoidStore 30 min | [docs.booster.tech](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) |
| Battery cycle life | 500 cycles | ≥500 | [docs.booster.tech](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charging time | 2 h | ≤2 h | [docs.booster.tech](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| AI compute | 48 TOPS | Geek (dense); Education 117 TOPS; Professional 200 TOPS | [docs.booster.tech](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) |
| AI compute | 117 TOPS | Education edition | [docs.booster.tech](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) |
| AI compute | 200 TOPS | Professional edition | [docs.booster.tech](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) |

### Manipulation

| Spec | Value | Note | Source |
|---|---|---|---|
| Hands | optional | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/booster-k1) |

### Actuation & Joints

| Spec | Value | Note | Source |
|---|---|---|---|
| DoF per leg | 6 |  | [docs.booster.tech](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) |
| DoF per arm | 4 |  | [docs.booster.tech](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) |
| Head DoF | 2 |  | [docs.booster.tech](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) |
| Max joint torque | 60 N·m | product page | [docs.booster.tech](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Sales status | shipping-now | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/booster-k1) |
| Who can buy | anyone | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/booster-k1) |
| Price | 9,000 EUR | list price (reseller price); HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/booster-k1) |
| Price (USD equivalent) | 10,103 USD | EUR list price at ECB reference rate; HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/booster-k1) |
| Delivered price to US | 11,999 USD | before sales tax; route: seller: Maverick Drone; HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/booster-k1) |
| Delivered price to Germany | 8,925 EUR | incl. 19% VAT; route: seller: Generation Robots; HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/booster-k1) |
| Route to US | reseller | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/booster-k1) |
| Route to EU | reseller | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/booster-k1) |
| Sellers listed | 6 | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/booster-k1) |
| Documented uses | Robotics R&D; Teaching / education; Learn and tinker; Demo / showpiece | HumanoidStore open data (CC BY 4.0), checked 2026-10 | [humanoidstore.co](https://humanoidstore.co/robots/booster-k1) |

### Support & warranty

| Spec | Value | Note | Source |
|---|---|---|---|
| Warranty period | 3 months (Geek Edition); 1 year (Education, Professional); extended warranty available | Warranty information per edition | [booster.tech](https://www.booster.tech/booster-k1) |

## Documents

- [HumanoidStore datasheet – Booster Robotics K1 (CC BY 4.0)](https://humanoidstore.co/robots/booster-k1) · [archived copy](https://web.archive.org/web/20261026204534/https://humanoidstore.co/robots/booster-k1)
- [Booster K1 manual: specifications](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) · [archived copy](https://web.archive.org/web/20261108101639/https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications)
- [Booster K1 product page](https://www.booster.tech/booster-k1?utm=google)

## Sources

- Official page: [booster.tech](https://www.booster.tech/booster-k1) · [archived copy](https://web.archive.org/web/20260914015012/https://www.booster.tech/booster-k1)
- [docs.booster.tech](https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications) · [archived copy](https://web.archive.org/web/20261108101639/https://docs.booster.tech/docs/product-manual/k1/getting-started/specifications)
- [github.com](https://github.com/BoosterRobotics/booster_robotics_sdk)
- [github.com](https://github.com/BoosterRobotics/booster_assets/blob/main/robots/K1/K1_22dof.urdf)
- [github.com](https://github.com/BoosterRobotics/booster_assets/blob/main/robots/K1/K1_22dof.xml)
- [github.com](https://github.com/BoosterRobotics/booster_robotics_sdk_ros2)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-26). Source repository: https://github.com/htcrefactor/robot-catalog*
