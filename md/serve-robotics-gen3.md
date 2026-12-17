# Serve Robotics Serve Gen3

> Third-generation Level 4 sidewalk food-delivery robot built with Magna, running on Uber Eats and other platforms in US cities.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=serve-robotics-gen3
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/serve-robotics-gen3.json
- Category: Outdoor delivery
- Locomotion: Wheeled
- Manufacturer: Serve Robotics (United States)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Max speed | 4.92 m/s (17.7 km/h) |
| Runtime | 14 h |
| Released | 2024 |
| Status | Commercial |
| Price | top speed 11 mph, range 48 mi, cargo 15 gal per investor deck |
| Compute | NVIDIA Jetson Orin |
| Sensors | Ouster REV7 digital LiDAR, Cameras |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Full spec sheet

18 values from 2 documents, checked against maker sources on 2026-11-04.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Unveiled | 2024-10-16 | first units off Magna line Oct 2024 | [globenewswire.com](https://www.globenewswire.com/news-release/2024/10/16/2963910/0/en/Serve-Robotics-Rolls-Out-Third-Generation-Autonomous-Delivery-Robot-Platform-Upgrade-Will-Support-National-Scaling.html) |
| Contract manufacturer | Magna International (final assembly in North America) |  | [globenewswire.com](https://www.globenewswire.com/news-release/2024/10/16/2963910/0/en/Serve-Robotics-Rolls-Out-Third-Generation-Autonomous-Delivery-Robot-Platform-Upgrade-Will-Support-National-Scaling.html) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Top speed | 11 mph | Gen2: 7 mph | [sec.gov](https://www.sec.gov/Archives/edgar/data/1832483/000183248326000034/finalserve_investorxdeck.htm) · slide 11 |
| Drivetrain suspension | yes | new drivetrain with suspension | [globenewswire.com](https://www.globenewswire.com/news-release/2024/10/16/2963910/0/en/Serve-Robotics-Rolls-Out-Third-Generation-Autonomous-Delivery-Robot-Platform-Upgrade-Will-Support-National-Scaling.html) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Range | 48 mi | Gen2: 23 mi | [sec.gov](https://www.sec.gov/Archives/edgar/data/1832483/000183248326000034/finalserve_investorxdeck.htm) · slide 11 |
| Operating time | 14 h | Gen2: 10 h | [sec.gov](https://www.sec.gov/Archives/edgar/data/1832483/000183248326000034/finalserve_investorxdeck.htm) · slide 11 |

### Environment & Protection

| Spec | Value | Note | Source |
|---|---|---|---|
| Weather (temperature) | −4 to 113 °F | Gen2: 32–104 °F | [sec.gov](https://www.sec.gov/Archives/edgar/data/1832483/000183248326000034/finalserve_investorxdeck.htm) · slide 11 |
| Weather (rain) | Heavy rain | improved water resistance vs Gen2 (light rain) | [sec.gov](https://www.sec.gov/Archives/edgar/data/1832483/000183248326000034/finalserve_investorxdeck.htm) · slide 11 |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| LiDAR | Ouster REV7 digital lidar |  | [globenewswire.com](https://www.globenewswire.com/news-release/2024/10/16/2963910/0/en/Serve-Robotics-Rolls-Out-Third-Generation-Autonomous-Delivery-Robot-Platform-Upgrade-Will-Support-National-Scaling.html) |
| Sensors | Full-stack AV sensors; upgraded sensor suite |  | [sec.gov](https://www.sec.gov/Archives/edgar/data/1832483/000183248326000034/finalserve_investorxdeck.htm) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| Compute | NVIDIA Jetson Orin | 5× more on-board compute than Gen2 | [globenewswire.com](https://www.globenewswire.com/news-release/2024/10/16/2963910/0/en/Serve-Robotics-Rolls-Out-Third-Generation-Autonomous-Delivery-Robot-Platform-Upgrade-Will-Support-National-Scaling.html) |

### Connectivity & Interfaces

| Spec | Value | Note | Source |
|---|---|---|---|
| Connectivity | Redundant connectivity |  | [sec.gov](https://www.sec.gov/Archives/edgar/data/1832483/000183248326000034/finalserve_investorxdeck.htm) |

### Payload & Mounting

| Spec | Value | Note | Source |
|---|---|---|---|
| Cargo | 15 gal | 4 × 16-inch pizzas; 15% more volume than Gen2 | [sec.gov](https://www.sec.gov/Archives/edgar/data/1832483/000183248326000034/finalserve_investorxdeck.htm) · slide 11 |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Braking | Fail-safe mechanical braking; enhanced emergency braking stops 40% more quickly |  | [globenewswire.com](https://www.globenewswire.com/news-release/2024/10/16/2963910/0/en/Serve-Robotics-Rolls-Out-Third-Generation-Autonomous-Delivery-Robot-Platform-Upgrade-Will-Support-National-Scaling.html) |
| Collision avoidance | Autonomous collision avoidance |  | [globenewswire.com](https://www.globenewswire.com/news-release/2024/10/16/2963910/0/en/Serve-Robotics-Rolls-Out-Third-Generation-Autonomous-Delivery-Robot-Platform-Upgrade-Will-Support-National-Scaling.html) |

### Controls & Operation

| Spec | Value | Note | Source |
|---|---|---|---|
| Autonomy | Level 4 autonomy |  | [sec.gov](https://www.sec.gov/Archives/edgar/data/1832483/000183248326000034/finalserve_investorxdeck.htm) |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Unit cost | 65% reduction vs Gen2 | press release: manufacturing cost halved | [sec.gov](https://www.sec.gov/Archives/edgar/data/1832483/000183248326000034/finalserve_investorxdeck.htm) |
| Deployment | 2,000 units deployed on Uber Eats (2,000th robot Dec 2025) |  | [sec.gov](https://www.sec.gov/Archives/edgar/data/1832483/000183248326000034/finalserve_investorxdeck.htm) |

## Documents

- [Serve Robotics Gen3 press release (GlobeNewswire, 2024-10-16)](https://www.globenewswire.com/news-release/2024/10/16/2963910/0/en/Serve-Robotics-Rolls-Out-Third-Generation-Autonomous-Delivery-Robot-Platform-Upgrade-Will-Support-National-Scaling.html)
- [Serve Robotics investor deck (SEC EDGAR exhibit, 2026)](https://www.sec.gov/Archives/edgar/data/1832483/000183248326000034/finalserve_investorxdeck.htm)

## Notes

serverobotics.com/robot is service copy with no specification table, so the figures come from the maker's own launch release (16 Oct 2024, via GlobeNewswire) and its SEC investor deck: Level 4 sidewalk robot built with Magna, top speed 11 mph, 48 mi range, 15 gal cargo, NVIDIA Jetson Orin, Ouster REV7 lidar. Payload, mass and dimensions are not published in either document.

## Sources

- Official page: [serverobotics.com](https://www.serverobotics.com/robot)
- [globenewswire.com](https://www.globenewswire.com/news-release/2024/10/16/2963910/0/en/Serve-Robotics-Rolls-Out-Third-Generation-Autonomous-Delivery-Robot-Platform-Upgrade-Will-Support-National-Scaling.html)
- [sec.gov](https://www.sec.gov/Archives/edgar/data/1832483/000183248326000034/finalserve_investorxdeck.htm)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-18). Source repository: https://github.com/htcrefactor/robot-catalog*
