# Ascento Ascento Guard

> Two-wheeled, legged self-balancing autonomous outdoor security patrol robot sold as RaaS, with autonomous charging and 8 h+ battery (2023 launch spec: <30 kg, 4.5 h).

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=ascento-guard
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/ascento-guard.json
- Category: Wheel-legged
- Locomotion: Wheel-legged
- Manufacturer: Ascento (Switzerland)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Wheels | 2 |
| Runtime | 8 h |
| Released | 2023 |
| Status | Commercial |
| Price | Robotics-as-a-Service (hired by the hour); no list price |
| Sensors | Thermal camera, RGB camera, Infrared camera, Microphone & speaker, GPS |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Battery and charging

- Auto-dock: yes
- Dock type: charging dock

Only battery and charging values the maker states are recorded here. Capacity is in Wh, full charge time in minutes (upper bound of a stated range), and a value the maker does not state is left out rather than estimated. Nothing is scored or ranked.

## Full spec sheet

26 values from 4 documents, checked against maker sources on 2026-11-04.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Generations | Ascento Guard (2023); Ascento Guard 2.0 (Nov 2024) |  | [therobotreport.com](https://www.therobotreport.com/ascento-guard-2-0-ready-security-duty-large-facilities/) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Weight | <30 kg | 2023 launch spec | [therobotreport.com](https://www.therobotreport.com/ascento-launches-nimble-guard-robot-following-a-new-4-3m-funding-round/) |
| Length | 50–90 cm | 2023 launch spec; variable | [therobotreport.com](https://www.therobotreport.com/ascento-launches-nimble-guard-robot-following-a-new-4-3m-funding-round/) |
| Width | 70 cm | 2023 launch spec | [therobotreport.com](https://www.therobotreport.com/ascento-launches-nimble-guard-robot-following-a-new-4-3m-funding-round/) |
| Height | 50 cm | 2023 launch spec | [therobotreport.com](https://www.therobotreport.com/ascento-launches-nimble-guard-robot-following-a-new-4-3m-funding-round/) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Driving speed | 3.1 mph | autonomous patrol speed (≈5 km/h) | [aaae.org](https://aaae.org/hubfs/20260603_Onepager_Ascento%20Guard.pdf?hsLang=en) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Battery life | >8 h | current site; Guard 2.0 'up to 8 hours'; 2023 launch spec 4.5 h | [ascento.ai](https://www.ascento.ai/) |
| Battery life (2023 launch) | 4.5 h | first generation | [therobotreport.com](https://www.therobotreport.com/ascento-launches-nimble-guard-robot-following-a-new-4-3m-funding-round/) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charging ratio | 4:1 | Guard 2.0 (runtime:charge) | [therobotreport.com](https://www.therobotreport.com/ascento-guard-2-0-ready-security-duty-large-facilities/) |
| Charging | Autonomous charging (dock) |  | [ascento.ai](https://www.ascento.ai/) |

### Environment & Protection

| Spec | Value | Note | Source |
|---|---|---|---|
| Weather | All-weather: rain, snow, wind |  | [ascento.ai](https://www.ascento.ai/) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| Cameras | 4 | 360° view | [aaae.org](https://aaae.org/hubfs/20260603_Onepager_Ascento%20Guard.pdf?hsLang=en) |
| Thermal camera | Yes; Guard 2.0 thermal camera 160% higher resolution than Gen 1 | https://www.therobotreport.com/ascento-guard-2-0-ready-security-duty-large-facilities/ | [ascento.ai](https://www.ascento.ai/) |
| Payload cameras | Thermal, RGB and infrared cameras |  | [ascento.ai](https://www.ascento.ai/) |
| Night detection range | 2× front, 5× sides/rear vs Gen 1 | Guard 2.0 | [therobotreport.com](https://www.therobotreport.com/ascento-guard-2-0-ready-security-duty-large-facilities/) |
| Microphone & speaker | Yes; 2-way communication | https://aaae.org/hubfs/20260603_Onepager_Ascento%20Guard.pdf?hsLang=en | [ascento.ai](https://www.ascento.ai/) |
| Localisation | GPS & RTK | https://aaae.org/hubfs/20260603_Onepager_Ascento%20Guard.pdf?hsLang=en | [ascento.ai](https://www.ascento.ai/) |

### Connectivity & Interfaces

| Spec | Value | Note | Source |
|---|---|---|---|
| Cellular | 4G | 2023 launch spec | [therobotreport.com](https://www.therobotreport.com/ascento-launches-nimble-guard-robot-following-a-new-4-3m-funding-round/) |
| Wi-Fi | Yes | 2023 launch spec | [therobotreport.com](https://www.therobotreport.com/ascento-launches-nimble-guard-robot-following-a-new-4-3m-funding-round/) |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Self-righting | Self-balances and self-rights after a fall | https://www.therobotreport.com/ascento-guard-2-0-ready-security-duty-large-facilities/ | [ascento.ai](https://www.ascento.ai/) |

### Controls & Operation

| Spec | Value | Note | Source |
|---|---|---|---|
| Detections | People, perimeter/fence integrity, open doors/windows/gates, lights, thermal anomalies, floods/fire, parking control |  | [ascento.ai](https://www.ascento.ai/) |
| App | Ascento web app: configurable patrol scheduling, AI reports, end-to-end encrypted live communication, VMS integration |  | [ascento.ai](https://www.ascento.ai/) |

### Audio, Lights & HMI

| Spec | Value | Note | Source |
|---|---|---|---|
| Spotlights | 3× brighter than Gen 1 | Guard 2.0 | [therobotreport.com](https://www.therobotreport.com/ascento-guard-2-0-ready-security-duty-large-facilities/) |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Uptime guarantee | 95 % | 24/7 tech support hotline | [ascento.ai](https://www.ascento.ai/) |
| Pilot program fee | 18,000 USD | 3-month RaaS pilot incl. setup, 24/7 support and repairs | [aaae.org](https://aaae.org/hubfs/20260603_Onepager_Ascento%20Guard.pdf?hsLang=en) |
| Business model | Robotics-as-a-Service (hired by the hour) |  | [therobotreport.com](https://www.therobotreport.com/ascento-launches-nimble-guard-robot-following-a-new-4-3m-funding-round/) |

## Documents

- [Ascento homepage (Ascento Guard)](https://www.ascento.ai/) · [archived copy](https://web.archive.org/web/20261106023652/https://www.ascento.ai/)
- [Ascento Guard one-pager (Ascento, Jun 2026, hosted by AAAE)](https://aaae.org/hubfs/20260603_Onepager_Ascento%20Guard.pdf?hsLang=en)
- [The Robot Report – Ascento Guard launch specs (Sep 2023)](https://www.therobotreport.com/ascento-launches-nimble-guard-robot-following-a-new-4-3m-funding-round/) · [archived copy](https://web.archive.org/web/20260606122952/https://www.therobotreport.com/ascento-launches-nimble-guard-robot-following-a-new-4-3m-funding-round/)
- [The Robot Report – Ascento Guard 2.0 (Nov 2024)](https://www.therobotreport.com/ascento-guard-2-0-ready-security-duty-large-facilities/) · [archived copy](https://web.archive.org/web/20261112043753/https://www.therobotreport.com/ascento-guard-2-0-ready-security-duty-large-facilities/)

## Notes

Ascento's own site (checked 2026-11-17) states 8 h battery life with fast charging and 24/7 availability for Guard, sold only as Robotics-as-a-Service. The maker's September 2023 launch factsheet, as reported at launch, gave 4.5 h and a walking speed of about 1.4 m/s with a system weight under 30 kg; those figures are press-sourced and the runtime conflict is recorded here rather than resolved. Ascento publishes no product page with a full specification table, so mass, dimensions and speed stay empty.

## Sources

- Official page: [ascento.ai](https://www.ascento.ai/) · [archived copy](https://web.archive.org/web/20261106023652/https://www.ascento.ai/)
- [therobotreport.com](https://www.therobotreport.com/ascento-launches-nimble-guard-robot-following-a-new-4-3m-funding-round/) · [archived copy](https://web.archive.org/web/20260606122952/https://www.therobotreport.com/ascento-launches-nimble-guard-robot-following-a-new-4-3m-funding-round/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-22). Source repository: https://github.com/htcrefactor/robot-catalog*
