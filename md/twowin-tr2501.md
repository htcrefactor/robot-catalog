# TWOWIN Technology TR2501

> Wheeled humanoid research platform with a 27-DoF body, two 7-DoF arms, a 1,000 mm lift and a four-wheel omnidirectional base, sold to universities and labs for VLA and embodied-AI work.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=twowin-tr2501
- Category: Humanoid
- Locomotion: Wheeled
- Manufacturer: TWOWIN Technology (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Weight | 180 kg |
| Payload | 12 kg |
| Wheels | 4 |
| Degrees of freedom | 27 |
| Released | 2026 |
| Status | Commercial |
| ROS | yes |
| On-board compute | yes |
| Compute | T1508 'brain plus cerebellum' controller (AI inference and motion control in one unit) on NVIDIA Jetson Thor, up to 2,070 TFLOPS FP4, 128 GB unified memory |
| Sensors | Hybrid solid-state LiDAR, 4 depth cameras (head, wrists, chassis) |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Full spec sheet

The full spec sheet for this robot is still being researched; the catalog core fields above are every value recorded so far.

## Notes

Maker release 2026-12-01 (TWOWIN Technology, Shenzhen; 图为科技): 27 DoF in total, two 7-DoF arms with 714 mm reach and 12 kg peak end-effector payload, four-wheel four-drive omnidirectional base rated for 200 kg (spin in place and lateral travel), 1,000 mm vertical lift, 180 kg robot, hybrid solid-state LiDAR plus four depth cameras (head, wrists, chassis), T1508 controller on Jetson Thor up to 2,070 TFLOPS with 128 GB unified memory, ROS 2 with Python 3.12+, Isaac Sim / Isaac Lab / Isaac GR00T toolchains, VR teleoperation with Quest 3 or PICO 4. TFLOPS is kept out of compute_tops, which is in TOPS. No price and no overall dimensions are published; the maker sells complete units and custom configurations to labs.

## Sources

- Official page: [twowinit.com](https://www.twowinit.com/web/index.php?classid=22&id=638&lanstr=zh_cn&topclassid=19)
- [twowinit.com](https://www.twowinit.com/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-05). Source repository: https://github.com/htcrefactor/robot-catalog*
