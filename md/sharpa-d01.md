# Sharpa D01

> Sharpa's D01 dexterous upper-body humanoid: 66 DOF with Wave hands, 7-DOF arms and whole-body tactile E-skin, built for manipulation research and teleoperation data collection.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=sharpa-d01
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/sharpa-d01.json
- Category: Humanoid
- Manufacturer: Sharpa (Singapore)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 594 mm |
| Width | 495 mm |
| Height | 1,624 mm |
| Weight | 40 kg |
| Payload | 5 kg |
| Degrees of freedom | 66 |
| Released | 2026 |
| Status | Announced |
| SDK | yes |
| SDK name | Native teleoperation system; 1000 Hz control |
| On-board compute | NVIDIA Jetson Thor (128 GB LPDDR5X) |
| Sensors | Head stereo camera (3.7 MP, 60 Hz), 2x wrist fisheye cameras (3 MP, 200-degree FoV), Whole-body tactile E-skin (0.1-20 N per taxel, 0.2 N resolution, 10 mm spatial resolution, 100 Hz) |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Full spec sheet

The full spec sheet for this robot is still being researched; the catalog core fields above are every value recorded so far.

## Notes

Maker spec sheet: height 1,109-1,624 mm depending on folding (1,624 mm standing entered here), 495 mm wide x 594 mm long, about 40 kg WITHOUT the chassis, 66 DOF with hands (head 3, arms 7 x 2, Wave hands 22 x 2, torso 5 - no leg or wheel DOF appear in the total), dual-arm span 1,900 mm, rated 5 kg payload per arm, end-effector speed >10.5 m/s, +/-0.2 mm repeatability, up to 1,000 Hz control, 1000BASE-T Ethernet and Wi-Fi 6, Jetson Thor with 128 GB LPDDR5X, head stereo camera and wrist fisheye cameras, body tactile E-skin. Announced at IROS 2026 (2026-09-28, PR Newswire). Locomotion left empty because the maker lists no leg or drive DOF for D01 and its weight is quoted without a chassis; battery, runtime and price are not published.

## Sources

- Official page: [sharpa.com](https://www.sharpa.com/pages/d01)
- [sharpa.com](https://www.sharpa.com/)
- [prnewswire.com](https://www.prnewswire.com/news-releases/sharpa-unveils-three-flagship-products-d01-robot-w02-dexterous-hand-and-ae01-data-glove-at-iros-2026-302892129.html)

Listed by these directories (discovery only, never used as a spec source):

- [humanoid.guide](https://humanoid.guide/product/d01/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-20). Source repository: https://github.com/htcrefactor/robot-catalog*
