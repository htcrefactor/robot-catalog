# Vstone AirZero

> Vstone's cart-type dual-arm robot: a humanoid upper body with two 7-motor arms and a lift column on a four-wheel independently steered base, sold for physical-AI work from floor level up to cupboard height.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=vstone-airzero
- Category: Humanoid
- Locomotion: Wheeled
- Manufacturer: Vstone (Japan)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 616 mm |
| Width | 530 mm |
| Height | 1,522 mm |
| Weight | 97 kg |
| Wheel diameter | 203 mm |
| Wheels | 4 |
| Battery | 1,440 Wh |
| Released | 2026 |
| Status | Commercial |
| ROS | yes |
| On-board compute | yes |
| Compute | YUAN Pandora or ARC6N0 NX, both with an NVIDIA Jetson Orin NX 16GB; the mobile build adds a separate ROS PC for the cart |
| Sensors | Intel RealSense D435i RGB-D camera, Livox Mid-360 3D LiDAR (two in the mobile example build), RGB camera in each gripper, Microphone and speaker |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Full spec sheet

The full spec sheet for this robot is still being researched; the catalog core fields above are every value recorded so far.

## Notes

Sales started 2026-11-30 (model VS-MPR-01; development was announced in July 2026). Maker example build: 530 x 616 x 1,522 mm with the lift at its top, about 97 kg, LiFe battery 24 V / 1,440 Wh or AC 100 V, 28 motors (wheels 8, arms 7x2, lift 1, head 3, grippers 1x2). Vstone states a motor count, not a DoF count, so dof stays empty, as do payload, speed and runtime, which the maker does not publish. All four wheels steer independently and have independent suspension (203 mm wheels), so the robot can move sideways without turning. Indoor use only. ROS 2, MuJoCo and NVIDIA Isaac Sim are supported and a 3D model of the body ships with the robot for sim-to-real work. Grippers follow the open-source YUBI design and can be swapped for other end effectors; a face module and a fixed mounting stay are order options. Shown at RoboNext 2026 in Osaka, 2-4 December 2026.

## Sources

- Official page: [vstone.co.jp](https://www.vstone.co.jp/products/vs_mpr_01/index.html)
- [prtimes.jp](https://prtimes.jp/main/html/rd/p/000000116.000038478.html)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-01). Source repository: https://github.com/htcrefactor/robot-catalog*
