# Droid (formerly Open Droids) R2D3

> Open dual-arm mobile manipulation platform: differential-drive base, lifting torso, two RealMan arms, ROS 2 Jazzy workspace with Gazebo/MuJoCo simulation.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=droid-r2d3
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/droid-r2d3.json
- Category: Mobile platform
- Locomotion: Wheeled
- Manufacturer: Droid (formerly Open Droids) (United States)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Status | Research |
| ROS | yes |
| Sensors | 2D lidar, IMU, ZED 2 stereo camera (pan/tilt head), Intel RealSense D435 wrist camera per arm |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Full spec sheet

12 values from 2 documents, checked against maker sources on 2026-12-29.

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Drive type | Differential drive |  | [github.com](https://github.com/Open-Droids-robot/R2D3_ros2) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| Lidar | 2D lidar | On the mobile base | [github.com](https://github.com/Open-Droids-robot/R2D3_ros2) |
| IMU | Yes | On the mobile base | [github.com](https://github.com/Open-Droids-robot/R2D3_ros2) |
| Head camera | ZED 2 stereo camera on a pan/tilt neck |  | [github.com](https://github.com/Open-Droids-robot/R2D3_ros2) |
| Wrist camera | Intel RealSense D435, one per arm |  | [github.com](https://github.com/Open-Droids-robot/R2D3_ros2) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| ROS version | ROS 2 Jazzy |  | [github.com](https://github.com/Open-Droids-robot/R2D3_ros2) |
| Simulation | Gazebo Harmonic or MuJoCo | Same URDF, topics, frames and controllers as the real robot (README) | [github.com](https://github.com/Open-Droids-robot/R2D3_ros2) |

### Manipulation

| Spec | Value | Note | Source |
|---|---|---|---|
| Arm model | RealMan RM65-B | Variant option; 2 arms | [github.com](https://github.com/Open-Droids-robot/R2D3_ros2) |
| Arm model | RealMan RM75-B | Variant option; 2 arms | [github.com](https://github.com/Open-Droids-robot/R2D3_ros2) |
| Lifting torso | Lifting column that raises and lowers both arms |  | [github.com](https://github.com/Open-Droids-robot/R2D3_ros2) |

### Actuation & Joints

| Spec | Value | Note | Source |
|---|---|---|---|
| DoF per arm | 6 | RM65-B variant | [github.com](https://github.com/Open-Droids-robot/R2D3_ros2) |
| DoF per arm | 7 | RM75-B variant | [github.com](https://github.com/Open-Droids-robot/R2D3_ros2) |

## Documents

- [Droid R2D3 platform page](https://droid.org/droids/r2d3)
- [R2D3_ros2 README (Open Droids / Droid)](https://github.com/Open-Droids-robot/R2D3_ros2)

## Notes

Development platform; Droid states payload, reach, speed, runtime, price and lead time must be confirmed per build, so those fields stay empty (competitor-listed height/speed/price not copied). Competitor listing (humanoid.guide, 2026-12-28) is why it was added.

## Sources

- Official page: [droid.org](https://droid.org/droids/r2d3)
- [github.com](https://github.com/Open-Droids-robot/R2D3_ros2)

Listed by these directories (discovery only, never used as a spec source):

- [humanoid.guide](https://humanoid.guide/product/r2d3-humanoid-robot)

---

*Robot Catalog — generated from data/robots.json (last merged 2027-01-02). Source repository: https://github.com/htcrefactor/robot-catalog*
