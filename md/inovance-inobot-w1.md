# Inovance Technology InoBot W1

> Inovance's liquid-cooled wheeled humanoid (omnidirectional steering chassis under 0.6 x 0.6 m, 7-DoF arms, EtherCAT whole-body bus) for industrial lines.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=inovance-inobot-w1
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/inovance-inobot-w1.json
- Category: Humanoid
- Locomotion: Wheeled
- Manufacturer: Inovance Technology (China)
- Verification: unconfirmed — no maker source found yet

## Core specs

| Field | Value |
|---|---|
| Runtime | 10 h |
| Battery | 3,600 Wh |
| IP rating | IP54 |
| Released | 2026 |
| Status | Pilot |
| SDK | yes |
| Compute | NVIDIA Thor (liquid-cooled), 2070 TOPS |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Full spec sheet

14 values from 1 document, checked against maker sources on 2026-12-17.

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Footprint (L x W) | within 0.6 x 0.6 m | chassis | [ciif.yixunsmart.com](https://ciif.yixunsmart.com/news/2109957381768278017) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Steering | Omnidirectional steering wheels | narrow-space navigation and in-place turning | [ciif.yixunsmart.com](https://ciif.yixunsmart.com/news/2109957381768278017) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Battery capacity | 3,600 Wh | stated as 3.6 度电 (3.6 kWh) | [ciif.yixunsmart.com](https://ciif.yixunsmart.com/news/2109957381768278017) |
| Runtime per charge | 600 min | 10 h | [ciif.yixunsmart.com](https://ciif.yixunsmart.com/news/2109957381768278017) |
| Hot-swap battery | Yes | dual battery modules, supports 7x24 continuous production | [ciif.yixunsmart.com](https://ciif.yixunsmart.com/news/2109957381768278017) |

### Environment & Protection

| Spec | Value | Note | Source |
|---|---|---|---|
| Ingress protection | IP54 |  | [ciif.yixunsmart.com](https://ciif.yixunsmart.com/news/2109957381768278017) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| AI compute | 2,070 TOPS | NVIDIA Thor, liquid-cooled | [ciif.yixunsmart.com](https://ciif.yixunsmart.com/news/2109957381768278017) |
| Chipset | NVIDIA Thor | liquid cooling loop integrated; full load sustained above 40 °C ambient | [ciif.yixunsmart.com](https://ciif.yixunsmart.com/news/2109957381768278017) |
| Secondary development | SDK covering sensors, whole-body joints, motion control and HRI | plus data-collection platform (collection, labelling, cleaning, training, evaluation, deployment) | [ciif.yixunsmart.com](https://ciif.yixunsmart.com/news/2109957381768278017) |

### Connectivity & Interfaces

| Spec | Value | Note | Source |
|---|---|---|---|
| EtherCAT | Whole-body EtherCAT bus | millisecond sync, microsecond latency | [ciif.yixunsmart.com](https://ciif.yixunsmart.com/news/2109957381768278017) |

### Manipulation

| Spec | Value | Note | Source |
|---|---|---|---|
| DoF per arm | 7 | in-house bionic arm, joint force sensors in all joints | [ciif.yixunsmart.com](https://ciif.yixunsmart.com/news/2109957381768278017) |
| End force control accuracy | within 3 N | end effector; real-time collision detection | [ciif.yixunsmart.com](https://ciif.yixunsmart.com/news/2109957381768278017) |
| End effector options | Gripper; dexterous hand; pneumatic gripper; suction cup | modular, replaceable | [ciif.yixunsmart.com](https://ciif.yixunsmart.com/news/2109957381768278017) |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Noise level | <60 dB | whole machine | [ciif.yixunsmart.com](https://ciif.yixunsmart.com/news/2109957381768278017) |

## Documents

- [汇川技术首创液冷架构轮式人形 (CIIF 2026, Inovance)](https://ciif.yixunsmart.com/news/2109957381768278017)

## Notes

Shown at CIIF 2026 (Shanghai); Inovance's own CIIF write-up of 17 Dec 2026 is the only source opened, the maker product page was not found, so 'unconfirmed'. Stated: liquid-cooled Thor (2070 TOPS), IP54, <60 dB, chassis within 0.6 m x 0.6 m with omnidirectional steering wheels, 3.6 kWh battery for 10 h, dual hot-swap battery modules, in-house 7-DoF bionic arm with joint force sensors (end force control within 3 N), EtherCAT whole-body bus, SDK and data-collection platform. battery_wh from '3.6 kWh' (stated as 3.6 度电). Weight, height, payload, speed not published. Source quotes price/availability: none.

## Sources

- [ciif.yixunsmart.com](https://ciif.yixunsmart.com/news/2109957381768278017)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-17). Source repository: https://github.com/htcrefactor/robot-catalog*
