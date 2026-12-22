# Robotnik RB-VOGUI+

> Outdoor omnidirectional mobile manipulator combining Robotnik's RB-VOGUI base with a Universal Robots arm for agriculture and construction R&D.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=robotnik-rb-vogui-plus
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/robotnik-rb-vogui-plus.json
- Category: Mobile platform
- Locomotion: Wheeled
- Manufacturer: Robotnik (Spain)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 1,040 mm |
| Width | 650 mm |
| Height | 731 mm |
| Weight | 185.6 kg |
| Payload | 120 kg |
| Max speed | 2.5 m/s (9.0 km/h) |
| Wheels | 4 |
| Runtime | 6 h |
| Battery | 1,440 Wh |
| IP rating | IP50 |
| Status | Commercial |
| ROS | yes |
| Simulation models | URDF, Gazebo |
| On-board compute | yes |
| Compute | Integrated PC with Linux (Intel i7) |
| Sensors | RGBD camera, IMU, 2D safety LiDAR |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Fleet interoperability

- Integration interfaces: ROS 2
- Maker source: [robotnik.eu](https://robotnik.eu/products/mobile-robots/rb-vogui+)
- Maker wording: Maker product page: 'All Robotnik robots are modular and have a ROS 2-based architecture.'

Only a fleet interface standard or an integration interface the maker states is recorded here. Marketing wording such as 'open' is not read as VDA 5050 support, and a robot whose maker states nothing keeps no block.

## Official downloads

- datasheet · en — [RB-VOGUI datasheet (PDF)](https://robotnik.eu/wp-content/uploads/2023/03/Robotnik-RB-VOGUIDatasheet-230301-EN.pdf)
- urdf · en — [RB-VOGUI URDF (rbvogui_common)](https://github.com/RobotnikAutomation/rbvogui_common/blob/noetic-devel/rbvogui_description/urdf/bases/rbvogui_base.urdf.xacro)
- other · en — [RB-VOGUI Gazebo simulation (rbvogui_sim)](https://github.com/RobotnikAutomation/rbvogui_sim)

Only documents the maker publishes on its own site, documentation site or repository are listed here. A mirror, reseller or community copy is never linked, and a robot whose maker publishes none has no list rather than a guessed link.

## Full spec sheet

The full spec sheet for this robot is still being researched; the catalog core fields above are every value recorded so far.

## Notes

Robotnik datasheet (2023, UR arm version). Weight = 165 kg base + 20.6 kg arm. Newer 2026 datasheet lists UR7e/UR8/UR12e variants at 1044x776x742 mm, 130/105/115 kg payload, IP53.

## Sources

- Official page: [robotnik.eu](https://robotnik.eu/products/mobile-robots/rb-vogui+)
- [robotnik.eu](https://robotnik.eu/wp-content/uploads/2023/03/Robotnik-RB-VOGUIDatasheet-230301-EN.pdf)
- [robotnik.eu](https://robotnik.eu/products/mobile-robots/rb-vogui/)
- [github.com](https://github.com/RobotnikAutomation/rbvogui_common/blob/noetic-devel/rbvogui_description/urdf/bases/rbvogui_base.urdf.xacro)
- [github.com](https://github.com/RobotnikAutomation/rbvogui_sim)

Listed by these directories (discovery only, never used as a spec source):

- [data.robo2u.com](https://data.robo2u.com/robots/robotnik-rb-vogui)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-23). Source repository: https://github.com/htcrefactor/robot-catalog*
