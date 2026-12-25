# Clearpath Robotics (Rockwell Automation) Ridgeback

> Indoor omnidirectional mecanum-wheel base for carrying manipulators and heavy payloads in mobile-manipulation research.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=clearpath-ridgeback
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/clearpath-ridgeback.json
- Category: Mobile platform
- Locomotion: Wheeled
- Manufacturer: Clearpath Robotics (Rockwell Automation) (Canada)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 960 mm |
| Width | 793 mm |
| Height | 311 mm |
| Weight | 135 kg |
| Payload | 100 kg |
| Max speed | 1.1 m/s (4.0 km/h) |
| Wheels | 4 |
| Ground clearance | 18 mm |
| Min door width | 800 mm |
| Runtime | 15 h |
| Battery | 2,400 Wh |
| Status | Commercial |
| API | yes |
| SDK | yes |
| SDK name | ROS 2 Jazzy; MoveIt / MoveIt Pro |
| ROS | yes |
| ROS 2 | yes |
| SDK languages | C++, Python |
| API access | open |
| On-board compute | yes |
| Sensors | 2D LiDAR (front, optional rear), IMU, Wheel encoders |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Fleet interoperability

- Integration interfaces: ROS 2
- Maker source: [clearpathrobotics.com](https://clearpathrobotics.com/ridgeback-indoor-robot-platform/) · [archived copy](https://web.archive.org/web/20261117031034/https://clearpathrobotics.com/ridgeback-indoor-robot-platform/)
- Maker wording: Maker product page: the platform ships with ROS 2; 'Drivers and API' lists ROS 2 Jazzy.

Only a fleet interface standard or an integration interface the maker states is recorded here. Marketing wording such as 'open' is not read as VDA 5050 support, and a robot whose maker states nothing keeps no block.

## Battery and charging

- Battery chemistry: lead acid
- Full charge time: 480 min
- Dock type: charging cable

Only battery and charging values the maker states are recorded here. Capacity is in Wh, full charge time in minutes (upper bound of a stated range), and a value the maker does not state is left out rather than estimated. Nothing is scored or ranked.

## Official downloads

- manual · en — [Ridgeback user manual (Clearpath Robotics docs)](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · [archived copy](https://web.archive.org/web/20260811114652/https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback)
- sdk · en — [Clearpath robot packages (clearpath_robot)](https://github.com/clearpathrobotics/clearpath_robot)

Only documents the maker publishes on its own site, documentation site or repository are listed here. A mirror, reseller or community copy is never linked, and a robot whose maker publishes none has no list rather than a guessed link.

## Support & warranty

- Warranty period: 12 months from date of receipt
- Warranty scope: Conformity with the quoted specifications; excludes materials consumed or degraded in normal operation such as tires, batteries and weather stripping; void on misuse, unauthorised resale or non-payment
- Service model: Repair or replacement at Clearpath's option, using new or refurbished parts, when a claim is notified before the period ends
- Software support policy: Maintenance releases and patches issued by the manufacturer are provided at no cost during the warranty period to correct software problems
- Maker source: [clearpathrobotics.com](https://www.clearpathrobotics.com/assets/Clearpath_Terms&Conditions.pdf)

Only what the maker states on its own page or document is recorded here: warranty period, what the warranty covers, service model, software-support policy and spare-part availability. A value the maker does not state is left out, and nothing is scored or ranked.

## Full spec sheet

56 values from 3 documents, checked against maker sources on 2026-11-04.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Manufacturer address | Clearpath Robotics, by Rockwell Automation, 1425 Strasburg Rd. Suite 2A, Kitchener, ON N2R 1H2, Canada |  | [clearpathrobotics.com](https://clearpathrobotics.com/ridgeback-indoor-robot-platform/) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Length | 960 mm |  | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |
| Width | 793 mm |  | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |
| Height | 311 mm | from serial R100-0111; older units 296 mm | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · System Specifications |
| Weight | 135 kg |  | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |
| Ground / obstacle clearance | 18 mm |  | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Max speed | 1.1 m/s |  | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |
| Minimum controllable speed | 0.1 m/s | control loops accurately maintain velocities as low as 0.1 m/s | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · General Warnings |
| Max payload | 100 kg |  | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |
| Drive configuration | 4 independently driven omnidirectional (mecanum) wheels |  | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |
| Encoder resolution | 35,840 pulses/rev | high resolution encoders | [clearpathrobotics.com](https://clearpathrobotics.com/ridgeback-indoor-robot-platform/) · Features |
| Position control | exact position control within 3 degrees of maneuverability |  | [clearpathrobotics.com](https://clearpathrobotics.com/ridgeback-indoor-robot-platform/) · Features |
| Power | 800 W | typical use | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |

### Terrain & Navigation Limits

| Spec | Value | Note | Source |
|---|---|---|---|
| Door fit | fits through a standard 32 in (80 cm) door |  | [clearpathrobotics.com](https://clearpathrobotics.com/ridgeback-indoor-robot-platform/) · Features |
| Suspension | Passive suspension for floor transitions (e.g. concrete to carpet) |  | [clearpathrobotics.com](https://clearpathrobotics.com/ridgeback-indoor-robot-platform/) · Features |
| Operating environment | Indoor |  | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Battery chemistry | Marine-grade AGM sealed lead acid | two 8A31DTM Group-31 deep-cycle AGM batteries | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · Battery Charging |
| Battery voltage | 24 V | nominal | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |
| Battery capacity | 100 Ah |  | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |
| Operating time | 15 h | with max payload | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |
| Battery peak power | over 2000 W | short durations | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · Electrical System |
| Max depth of discharge | 80 % | do not allow batteries to reach 80% DoD | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · Battery Charging |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charge time | 8 h | approx. | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |
| Charger | Integrated onboard charger; mains cord in User Bay | times out after 12 h | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · Battery Charging |
| Charger input | 85-270 VAC 50/60 Hz |  | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · Battery Charging |
| Min battery temperature to charge | 10 °C |  | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · Battery Charging |
| Shore power | yes |  | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |

### Environment & Protection

| Spec | Value | Note | Source |
|---|---|---|---|
| Storage / operating temperature limits | -20 to 50 °C | batteries and robot | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · Battery Charging |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| LiDAR | Forward-facing 2D LiDAR included; optional rear LiDAR for 360° FOV |  | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · Shipment Contents |
| IMU | Onboard IMU (gyroscope) |  | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |
| Feedback | Encoders, onboard IMU, battery status, motor currents, wheel odometry |  | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · System Specifications |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| Computer | Onboard computer (Intel-based or Jetson developer kit) running Ubuntu |  | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · System Architecture |
| Microcontroller | 32-bit MCU, Gigabit Ethernet to computer (MCU at 192.168.131.2) |  | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) |
| Operating system | Ubuntu |  | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) |
| ROS version | ROS 2 Jazzy |  | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |
| Motion planning | MoveIt motion planner; MoveIt Pro |  | [clearpathrobotics.com](https://clearpathrobotics.com/ridgeback-indoor-robot-platform/) · Tech Specs |

### Connectivity & Interfaces

| Spec | Value | Note | Source |
|---|---|---|---|
| Communication | Ethernet, USB 3.0, RS232 |  | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |
| USB | USB3 ports in User Bay (to onboard computer) |  | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · User Bay |
| Ethernet | Ethernet ports in User Bay to onboard switch; subnet 192.168.131.x/24 |  | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · User Bay |
| Integration interfaces | ROS 2 |  | [clearpathrobotics.com](https://clearpathrobotics.com/ridgeback-indoor-robot-platform/) |

### Payload & Mounting

| Spec | Value | Note | Source |
|---|---|---|---|
| User power | 5 V @ 5 A; 12 V @ 7 A; 25.6 V @ 16 A | datasheet | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |
| User power | 20 A @ VBAT (24 V); 5 A @ 12 V; 5 A @ 5 V | user manual | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · System Specifications |
| Payload interface | Payload Integration Plate (e.g. UR5/UR10 arms); User Bay with user power panel |  | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Emergency stop | 4 red mushroom stop buttons (2 front, 2 rear) + stop reset; external motion-stop breakout on MCU |  | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · Stop Buttons |
| Max manual push speed | 0.5 m/s |  | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · Lifting and Transport |

### Controls & Operation

| Spec | Value | Note | Source |
|---|---|---|---|
| Control modes | Kinematic (forward, sideways, rotation); individual wheel velocities |  | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |
| Controller | Sony PS4 Bluetooth controller |  | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) |

### Audio, Lights & HMI

| Spec | Value | Note | Source |
|---|---|---|---|
| Body lights | 8 RGB lights (pair per corner), ROS-commandable |  | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · Body Lights |

### Transport & Storage

| Spec | Value | Note | Source |
|---|---|---|---|
| Shipping | Crate with fold-out ramp and ratchet straps |  | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · Getting Started |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Included | Onboard computer, front LiDAR, gyroscope/IMU, batteries, integrated charger, PS4 controller, quick start guide |  | [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · Shipment Contents |
| Compatible accessories | Franka Panda, UR10, SICK LMS-111 lidar, rear lidar |  | [clearpathrobotics.com](https://clearpathrobotics.com/ridgeback-indoor-robot-platform/) |
| Price | Contact sales for pricing |  | [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf) |

### Support & warranty

| Spec | Value | Note | Source |
|---|---|---|---|
| Warranty period | 12 months from date of receipt |  | [clearpathrobotics.com](https://www.clearpathrobotics.com/assets/Clearpath_Terms&Conditions.pdf) · §7 |
| Warranty scope | Conformity with the quoted specifications; excludes materials consumed or degraded in normal operation such as tires, batteries and weather stripping; void on misuse, unauthorised resale or non-payment |  | [clearpathrobotics.com](https://www.clearpathrobotics.com/assets/Clearpath_Terms&Conditions.pdf) · §7 |
| Service model | Repair or replacement at Clearpath's option, using new or refurbished parts, when a claim is notified before the period ends |  | [clearpathrobotics.com](https://www.clearpathrobotics.com/assets/Clearpath_Terms&Conditions.pdf) · §7 |
| Software support policy | Maintenance releases and patches issued by the manufacturer are provided at no cost during the warranty period to correct software problems |  | [clearpathrobotics.com](https://www.clearpathrobotics.com/assets/Clearpath_Terms&Conditions.pdf) · §7 |

## Documents

- [Ridgeback Data Sheet (May 2025)](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf)
- [Ridgeback User Manual (Clearpath docs, updated May 2025)](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · [archived copy](https://web.archive.org/web/20260811114652/https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback)
- [Ridgeback product page](https://clearpathrobotics.com/ridgeback-indoor-robot-platform/) · [archived copy](https://web.archive.org/web/20261117031034/https://clearpathrobotics.com/ridgeback-indoor-robot-platform/)

## Sources

- Official page: [clearpathrobotics.com](https://clearpathrobotics.com/ridgeback-indoor-robot-platform/) · [archived copy](https://web.archive.org/web/20261117031034/https://clearpathrobotics.com/ridgeback-indoor-robot-platform/)
- [storage.pardot.com](https://storage.pardot.com/92812/1748526548LF9RMqfY/RIDGEBACK_DATA_SHEET_May2025.pdf)
- [docs.clearpathrobotics.com](https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback) · [archived copy](https://web.archive.org/web/20260811114652/https://docs.clearpathrobotics.com/docs_robots/indoor_robots/ridgeback/user_manual_ridgeback)
- [github.com](https://github.com/clearpathrobotics/clearpath_robot)
- [clearpathrobotics.com](https://www.clearpathrobotics.com/assets/Clearpath_Terms&Conditions.pdf)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-26). Source repository: https://github.com/htcrefactor/robot-catalog*
