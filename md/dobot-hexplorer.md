# Dobot Hexplorer

> Six-legged bionic platform for research, inspection, guided-tour and field work, walking on an 18-DoF tripod gait with a 10 kg rated payload.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=dobot-hexplorer
- Category: Hexapod
- Locomotion: Legged
- Manufacturer: Dobot (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 863 mm |
| Width | 470 mm |
| Height | 480 mm |
| Weight | 20 kg |
| Payload | 10 kg |
| Max speed | 1.8 m/s (6.5 km/h) |
| Degrees of freedom | 18 |
| Runtime | 2.5 h |
| Battery | 504 Wh |
| Released | 2025 |
| Status | Commercial |
| API | yes |
| SDK | yes |
| SDK name | DOBOT Hexplorer SDK (dobot_hex_sdk) |
| ROS | yes |
| On-board compute | yes |
| Compute | x86_64 control platform with an Intel Core i7/i5 (6 cores, 16 threads), a 40 TOPS GPU and Ubuntu 22.04 with ROS 2 Humble |
| Sensors | Livox Mid360 LiDAR, Intel RealSense D435i depth camera, IMU |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Full spec sheet

The full spec sheet for this robot is still being researched; the catalog core fields above are every value recorded so far.

## Notes

Added 2026-11-29 from the maker's own material: DOBOT sells it through INFFNI, its consumer sub-brand (the INFFNI page is the product page; DOBOT launched it on 2025-07-09, recorded in DOBOT's 2025-09-22 prospectus). Standing 863 x 470 x 480 mm, 20 kg net (about 30 kg packaged), 18 DoF = 6 legs x 3 joints, 1.8 m/s, 20 cm obstacle, payload 10 kg rated / 15 kg maximum, 504 Wh, 2.5 h, 33 Nm peak at the knee, <=55 dB. Two pages of the same maker site disagree and the spec-table values are kept: maximum slope is 25 degrees on the Hexplorer page but 40 degrees on the Robot Series comparison table (slope is not a stored field, so nothing is entered); the comparison table prints '50 kWh' for the 504 Wh pack and a 44 cm folded height, where the Hexplorer page gives 73.4 x 47 x 44 cm folded and DOBOT's own brochure gives 24.4 cm. The specification table writes 'Veloz Mid360' for the LiDAR while the comparison table writes Livox Mid360; the sensor names follow the comparison table. The marketing line 'carries up to 5x its weight' is not a measured payload: the spec table's rated 10 kg is recorded. The IP rating is not stated. No price: the maker publishes none, and the USD 20,300 quotes found at RobotShop and BotPop are reseller prices.

## Sources

- Official page: [inffnitech.com](https://www.inffnitech.com/pages/hexplorer)
- [inffnitech.com](https://www.inffnitech.com/pages/robot-series)
- [github.com](https://github.com/Dobot-Team/dobot_hex_sdk)
- [github.com](https://github.com/Dobot-Team/dobot_hex_sdk/blob/main/wiki.md)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-11-29). Source repository: https://github.com/htcrefactor/robot-catalog*
