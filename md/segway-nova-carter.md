# Segway Robotics Nova Carter

> Complete AMR development platform with Jetson AGX Orin and 360° camera/LiDAR sensing for Isaac ROS and Nav2 development.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=segway-nova-carter
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/segway-nova-carter.json
- Category: Mobile platform
- Locomotion: Wheeled
- Manufacturer: Segway Robotics (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 722 mm |
| Width | 500 mm |
| Height | 556 mm |
| Weight | 49.6 kg |
| Payload | 50 kg |
| Max speed | 3.33 m/s (12.0 km/h) |
| Wheel diameter | 280 mm |
| Runtime | 8 h |
| Battery | 1,033 Wh |
| Released | 2023 |
| Status | Commercial |
| API | yes |
| SDK | yes |
| SDK name | NVIDIA Isaac ROS (nova_carter packages) |
| ROS | yes |
| ROS 2 | yes |
| SDK languages | C++, Python |
| Simulation models | URDF |
| On-board compute | yes |
| Compute | NVIDIA Jetson AGX Orin 64GB (2TB SSD, 10GbE) |
| Sensors | 3D LiDAR (Hesai XT32), 2x 2D LiDAR (RPLidar S2E), 4x stereo cameras (Hawk), 4x fisheye cameras (Owl), IMU, Magnetometer, Barometer |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Full spec sheet

The full spec sheet for this robot is still being researched; the catalog core fields above are every value recorded so far.

## Notes

Segway Robotics x NVIDIA reference AMR (Nova Orin architecture) on Segway RMP Lite 220 differential base. Top speed stated as ≥12 km/h unloaded (3.33 used). Front wheel 11 in (280 mm).

## Sources

- Official page: [robotics.segway.com](https://robotics.segway.com/nova-carter)
- [robotics.segway.com](https://robotics.segway.com/wp-content/uploads/2023/11/Nova-Carter-Product-Manual-v1.0.pdf)
- [nvidia-isaac-ros.github.io](https://nvidia-isaac-ros.github.io/v/release-3.2/robots/nova_carter/index.html)
- [github.com](https://github.com/nvidia-isaac-ros/nova_carter)
- [github.com](https://github.com/NVIDIA-ISAAC-ROS/nova_carter)
- [github.com](https://github.com/NVIDIA-ISAAC-ROS/nova_carter/blob/main/nova_carter_description/urdf/nova_carter.urdf.xacro)

Listed by these directories (discovery only, never used as a spec source):

- [roboticsrankings.com](https://roboticsrankings.com/robots/segway-robotics-nova-carter/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-19). Source repository: https://github.com/htcrefactor/robot-catalog*
