# Standard Robots DARWIN

> Standard Robots' DARWIN-01 industrial embodied robot: an omnidirectional wheeled base with a folding dual-arm upper body, built for shelf picking, machine tending and bin handling in warehouses and factories.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=standard-robots-darwin
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/standard-robots-darwin.json
- Category: Humanoid
- Locomotion: Wheeled
- Manufacturer: Standard Robots (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 680 mm |
| Width | 640 mm |
| Height | 1,736 mm |
| Weight | 200 kg |
| Payload | 10 kg |
| Max speed | 1.5 m/s (5.4 km/h) |
| Degrees of freedom | 23 |
| Runtime | 6 h |
| Battery | 1,440 Wh |
| Released | 2025 |
| Status | Commercial |
| SDK | yes |
| SDK name | VR remote operation, 5G teleoperation, secondary development |
| Sensors | 2x diagonal 2D LiDAR (360-degree), 3D LiDAR (optional), Depth camera, RGB camera (optional) |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Full spec sheet

The full spec sheet for this robot is still being researched; the catalog core fields above are every value recorded so far.

## Notes

Maker datasheet (DARWIN-01, distributed also by its Japanese partner): 680 x 640 x 1,736 mm standing (1,142 mm squatting, 859 mm folded), 200 kg body weight, 10 kg rated payload with a dexterous hand (5 kg with an industrial gripper), 23+ DOF including end effectors (chassis 3, waist 4, 7 per arm, head 2), 0-1,900 mm working range, 1.5 m/s maximum speed with omnidirectional drive, +/-10 mm and +/-1-degree docking accuracy, 48 V 30 Ah battery (=1,440 Wh, derived; the maker states only 48 V 30 Ah) for 6 h and 0.5 h charge to 80% DOD, 0-50 C, dual diagonal 2D LiDAR with optional 3D LiDAR plus depth camera and 360-degree aerial and floor obstacle avoidance, Wi-Fi and 5G, VR teleoperation for data collection. Launched 2025 and shown at WAIC 2025 with Mech-Mind picking software. Standard Robots' own product page lists only the OASIS mobile platforms, so the datasheet PDF is the maker spec source.

## Sources

- Official page: [en.standard-robots.com](https://en.standard-robots.com/blog-detail/id-74.html)
- [sr-trade.jp](https://sr-trade.jp/wp-content/uploads/2026/09/DARWIN-1-%E3%83%91%E3%83%B3%E3%83%95%E3%83%AC%E3%83%83%E3%83%88.pdf)

Listed by these directories (discovery only, never used as a spec source):

- [embodied.guide](https://embodied.guide/robots/standard-robots-darwin/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-25). Source repository: https://github.com/htcrefactor/robot-catalog*
