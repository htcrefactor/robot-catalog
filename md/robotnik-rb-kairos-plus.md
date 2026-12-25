# Robotnik RB-KAIROS+

> Indoor omnidirectional mobile manipulator integrating a Universal Robots e-Series arm on a 250 kg-payload mecanum platform.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=robotnik-rb-kairos-plus
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/robotnik-rb-kairos-plus.json
- Category: Mobile platform
- Locomotion: Wheeled
- Manufacturer: Robotnik (Spain)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 978 mm |
| Width | 776 mm |
| Height | 1,010 mm |
| Weight | 140 kg |
| Payload | 250 kg |
| Max speed | 1.5 m/s (5.4 km/h) |
| Wheels | 4 |
| Runtime | 6 h |
| Battery | 1,440 Wh |
| IP rating | IP52 |
| Released | 2020 |
| Status | Commercial |
| ROS | yes |
| Simulation models | URDF, Gazebo |
| On-board compute | yes |
| Compute | Intel i7 CPU |
| Sensors | RGBD camera, IMU, 2x 2D safety scanner |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Fleet interoperability

- Integration interfaces: ROS 2
- Maker source: [robotnik.eu](https://robotnik.eu/products/mobile-manipulators/rb-kairos/)
- Maker wording: Maker product page: 'All Robotnik robots are modular and have a ROS 2-based architecture.'

Only a fleet interface standard or an integration interface the maker states is recorded here. Marketing wording such as 'open' is not read as VDA 5050 support, and a robot whose maker states nothing keeps no block.

## Official downloads

- datasheet · en — [RB-KAIROS 5e datasheet 2024 (PDF)](https://robotnik.eu/wp-content/uploads/2024/07/Robotnik_Datasheet_RB-KAIROS-5e_2024_EN.pdf)
- urdf · en — [RB-KAIROS URDF (rbkairos_common)](https://github.com/RobotnikAutomation/rbkairos_common/blob/melodic-devel/rbkairos_description/urdf/bases/rbkairos_base.urdf.xacro)
- other · en — [RB-KAIROS Gazebo simulation (rbkairos_sim)](https://github.com/RobotnikAutomation/rbkairos_sim)

Only documents the maker publishes on its own site, documentation site or repository are listed here. A mirror, reseller or community copy is never linked, and a robot whose maker publishes none has no list rather than a guessed link.

## Full spec sheet

The full spec sheet for this robot is still being researched; the catalog core fields above are every value recorded so far.

## Notes

Robotnik 2024 datasheet, UR5e version (UR16e version 1410 mm tall, 153 kg). Weight = 115 kg base + 25 kg arm.

## Sources

- Official page: [robotnik.eu](https://robotnik.eu/products/mobile-manipulators/rb-kairos/)
- [robotnik.eu](https://robotnik.eu/wp-content/uploads/2024/07/Robotnik_Datasheet_RB-KAIROS-5e_2024_EN.pdf)
- [robotnik.eu](https://robotnik.eu/kairos-mobile-robot)
- [github.com](https://github.com/RobotnikAutomation/rbkairos_common/blob/melodic-devel/rbkairos_description/urdf/bases/rbkairos_base.urdf.xacro)
- [github.com](https://github.com/RobotnikAutomation/rbkairos_sim)

Listed by these directories (discovery only, never used as a spec source):

- [data.robo2u.com](https://data.robo2u.com/robots/robotnik-rb-kairos)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-25). Source repository: https://github.com/htcrefactor/robot-catalog*
