# Agile Robots Agile ONE S

> Open reference humanoid platform with onboard Jetson Thor compute and a choice of four-finger or two-finger hands.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=agile-robots-agile-one-s
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/agile-robots-agile-one-s.json
- Category: Humanoid
- Locomotion: Legged
- Manufacturer: Agile Robots (Germany)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Status | Commercial |
| On-board compute | yes |
| Compute | NVIDIA Jetson Thor + Intel Core i3 N305 base computing module |
| Security certifications | IEC 62443-4-1, TISAX |
| Sensors | Head RGB-D camera, Waist 3D LiDAR, Waist RGB-D camera, Back RGB-D camera |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Security and provenance

- Security certifications: IEC 62443-4-1, TISAX
- Maker source: [agile-robots.com](https://www.agile-robots.com/media/files/New_website/About_us/Certifications/AgileRobots_TISAX_Declaration_S5R0X1_EN.pdf)
- Maker source: [linkedin.com](https://www.linkedin.com/posts/agile-robots-se_agilerobots-cybersecurity-iec62443-activity-7513141214485995520-4mPn)
- Maker source: [agile-robots.com](https://www.agile-robots.com/en/about-us/)
- Checked: 2026-12-19
- Maker wording: Agile Robots publishes a TISAX assessment declaration (Scope S5R0X1, issued 10 March 2026, valid to 24 February 2029) and announced on 6 October 2026 that TÜV SÜD certified its secure product development lifecycle to IEC 62443-4-1 — company-level certificates recorded on each Agile Robots record.

Only what the maker's own security or compliance page states. An empty value means the maker does not publish it, not that the robot is insecure; nothing here scores or ranks a robot, and the assembly country is never inferred from where the maker is headquartered.

## Full spec sheet

7 values from 1 document, checked against maker sources on 2026-11-22.

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| Camera | Head RGB-D camera; RGB-D cameras at waist and back |  | [agile-robots.com](https://www.agile-robots.com/en/products/humanoid-robots/agile-one-s/) |
| LiDAR | 3D LiDAR at the waist |  | [agile-robots.com](https://www.agile-robots.com/en/products/humanoid-robots/agile-one-s/) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| Chipset | NVIDIA Jetson Thor (sensor processing and real-time inference) with Intel Core i3 N305 base computing module |  | [agile-robots.com](https://www.agile-robots.com/en/products/humanoid-robots/agile-one-s/) |
| Software stack | Open software stack; run the models and frameworks of your choice |  | [agile-robots.com](https://www.agile-robots.com/en/products/humanoid-robots/agile-one-s/) |

### Manipulation

| Spec | Value | Note | Source |
|---|---|---|---|
| Hand DoF | 9 | Agile four-finger dexterous hand option | [agile-robots.com](https://www.agile-robots.com/en/products/humanoid-robots/agile-one-s/) |
| Hand DoF | 1 | Two-finger gripper option | [agile-robots.com](https://www.agile-robots.com/en/products/humanoid-robots/agile-one-s/) |

### Controls & Operation

| Spec | Value | Note | Source |
|---|---|---|---|
| Control method | Whole-body control coordinating arms, torso and legs |  | [agile-robots.com](https://www.agile-robots.com/en/products/humanoid-robots/agile-one-s/) |

## Documents

- [Agile ONE S product page](https://www.agile-robots.com/en/products/humanoid-robots/agile-one-s/) · [archived copy](https://web.archive.org/web/20261025122731/https://www.agile-robots.com/en/products/humanoid-robots/agile-one-s/)

## Notes

Maker page gives no height, weight or speed. Hand options: four-finger 9 DoF hand or 1 DoF two-finger gripper.

## Sources

- Official page: [agile-robots.com](https://www.agile-robots.com/en/products/humanoid-robots/agile-one-s/) · [archived copy](https://web.archive.org/web/20261025122731/https://www.agile-robots.com/en/products/humanoid-robots/agile-one-s/)
- [agile-robots.com](https://www.agile-robots.com/media/files/New_website/About_us/Certifications/AgileRobots_TISAX_Declaration_S5R0X1_EN.pdf)
- [linkedin.com](https://www.linkedin.com/posts/agile-robots-se_agilerobots-cybersecurity-iec62443-activity-7513141214485995520-4mPn)
- [agile-robots.com](https://www.agile-robots.com/en/about-us/)

Listed by these directories (discovery only, never used as a spec source):

- [botupyourlife.com](https://botupyourlife.com/en/robots/agile-one-s/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-19). Source repository: https://github.com/htcrefactor/robot-catalog*
