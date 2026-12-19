# ANYbotics ANYmal B

> First-generation (Gen B) ANYmal research quadruped with torque-controlled ANYdrive joints, sold to research groups and early industrial pilots.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=anybotics-anymal-b
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/anybotics-anymal-b.json
- Category: Quadruped
- Locomotion: Legged
- Manufacturer: ANYbotics (Switzerland)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 800 mm |
| Width | 600 mm |
| Height | 700 mm |
| Weight | 30 kg |
| Payload | 10 kg |
| Max speed | 1 m/s (3.6 km/h) |
| Runtime | 4 h |
| IP rating | IP67 |
| Status | Discontinued |
| API | yes |
| SDK | yes |
| SDK name | ANYmal Research (ROS 1 control software, released to community members) |
| ROS | yes |
| Simulation models | URDF |
| Security certifications | ISO/IEC 27001 |
| Sensors | Rotating lidar, Depth cameras, Joint torque sensors (ANYdrive), IMU, Foot contact sensors |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Security and provenance

- Security certifications: ISO/IEC 27001
- Maker source: [anybotics.com](https://www.anybotics.com/news/anybotics-achieves-iso-27001-certification/)
- Checked: 2026-12-19
- Maker wording: ANYbotics holds ISO/IEC 27001 certification for its information security management system (announced 6 February 2026) — a company-level certificate recorded on each ANYmal record, not a certificate of the robot itself.

Only what the maker's own security or compliance page states. An empty value means the maker does not publish it, not that the robot is insecure; nothing here scores or ranks a robot, and the assembly country is never inferred from where the maker is headquartered.

## Full spec sheet

The full spec sheet for this robot is still being researched; the catalog core fields above are every value recorded so far.

## Notes

No Gen B product page remains on anybotics.com (the current ANYmal page is Gen D). Maker documents read: ANYbotics' own ANYmal overview sheet (2017/11) - 30 kg, payload up to 10 kg, 80x60x40 cm lying / 80x60x70 cm standing, up to 1.0 m/s, 2-4 h autonomy, IP67, ROS - and the ANYmal article by ANYbotics' P. Fankhauser in HazardEx (Dec 2018) - 30 kg, 12 ANYdrive joints, IP67, 2-4 h. Runtime recorded as the top of the maker's 2-4 h range; the maker's URDF package is on the ANYbotics GitHub organisation.

## Sources

- [anybotics.com](https://www.anybotics.com/hazardex_december_2018.pdf) · [archived copy](https://web.archive.org/web/20261208074207/https://www.anybotics.com/hazardex_december_2018.pdf)
- [github.com](https://github.com/ANYbotics/anymal_b_simple_description) · [archived copy](https://web.archive.org/web/20260424075355/https://github.com/ANYbotics/anymal_b_simple_description)
- [github.com](https://github.com/ANYbotics/anymal_b_simple_description/blob/master/urdf/anymal.urdf)
- [anybotics.com](https://www.anybotics.com/news/anybotics-achieves-iso-27001-certification/)

Listed by these directories (discovery only, never used as a spec source):

- [embodied.guide](https://embodied.guide/robots/anybotics-anymal-b/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-20). Source repository: https://github.com/htcrefactor/robot-catalog*
