# Sber Green

> Sber's Green humanoid from the Sber Robotics Center: a 180 cm, 41-DOF bipedal robot driven by GigaChat, demonstrated at AI Journey 2025 for kitting, sorting and lab-sample handling.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=sber-green
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/sber-green.json
- Category: Humanoid
- Locomotion: Legged
- Manufacturer: Sber (Russia)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Height | 1,800 mm |
| Weight | 75 kg |
| Max speed | 0.9 m/s (3.2 km/h) |
| Degrees of freedom | 41 |
| Released | 2025 |
| Status | Pilot |
| On-board compute | 1 CPU + 2 GPU (maker-disclosed) |
| Sensors | 8x RGB cameras, 2x LiDAR, Force/torque fingers, Inertial modules |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Full spec sheet

The full spec sheet for this robot is still being researched; the catalog core fields above are every value recorded so far.

## Notes

Maker page (sber.ru/robocenter/green) gives 180 cm, 75 kg and 41 degrees of freedom, and lists the demonstrated skills (spatial orientation, simple tasks, self-correction, natural-language speech through GigaChat) and target work (kitting and packing, test tubes and biological samples). Additional maker-disclosed figures from Sber's own technical presentation, reported 2025-11-21: 0.9 m/s, 8 RGB cameras + 2 LiDAR, 48 V battery, 1 CPU + 2 GPU compute, Ethernet and CAN-FD onboard network, force-torque fingers and inertial modules; the maker page's speed tile does not render a value for us, so the 0.9 m/s comes from that disclosure report. Presented at AI Journey on 2025-11-20/21; Sber said Green would be integrated into business processes soon, hence Pilot. No DOF breakdown, payload or runtime is published.

## Sources

- Official page: [sber.ru](https://sber.ru/robocenter/green)
- [habr.com](https://habr.com/ru/articles/968920/)

Listed by these directories (discovery only, never used as a spec source):

- [embodied.guide](https://embodied.guide/robots/sber-green/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-19). Source repository: https://github.com/htcrefactor/robot-catalog*
