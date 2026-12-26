# Namaste Humanoid-X

> Full-size general-purpose biped humanoid with a brain-inspired 'Wujie OS' dual-brain system for commercial service, inspection and housework.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=namaste-humanoid-x
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/namaste-humanoid-x.json
- Category: Humanoid
- Locomotion: Legged
- Manufacturer: Namaste (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Height | 1,680 mm |
| Weight | 57 kg |
| Payload | 50 kg |
| Max speed | 1.5 m/s (5.4 km/h) |
| Degrees of freedom | 56 |
| Runtime | 8 h |
| Released | 2026 |
| Status | Research |
| Sensors | 3D LiDAR (head module), Depth / RGB-D camera |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Full spec sheet

The full spec sheet for this robot is still being researched; the catalog core fields above are every value recorded so far.

## Notes

Maker site hsswai.com (合十思维（北京）科技, brand 'Namaste') found and opened 2026-11-17: its Humanoid-X parameter block states 168 cm, 57 kg, 56 DoF, 50 kg payload, 5.4 km/h (=1.5 m/s), 48 V, 8 h runtime, 350 N·m peak joint torque, RGBD camera, motor-driven; head module is a 250 mm unit with 3D LiDAR + depth camera. CONFLICT: the same page's full-body module breakdown gives 1750 mm tall, 500 mm wide, about 47 kg and 41 DoF, and the WRC 2026 maker brochure repeats both sets (168 cm/57 kg/56 DoF in its parameter table vs 1750 mm/≈47 kg/41 DoF in its full-body spec). Stored values are the headline parameter block that matches the launch brochure's parameter table; the 1750 mm/41 DoF figures are recorded here. Battery capacity is stated only as 48 V (no Ah/Wh), so battery_wh stays null.

## Sources

- Official page: [hsswai.com](https://hsswai.com/)
- [wrc.cie.org.cn](https://wrc.cie.org.cn/expo/company/787.html)
- [stdaily.com](https://www.stdaily.com/web/gdxw/2026-06/01/content_525834.html)
- [hsswai.com](https://hsswai.com/about)

Listed by these directories (discovery only, never used as a spec source):

- [embodied.guide](https://embodied.guide/robots/namaste-humanoid-x/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-26). Source repository: https://github.com/htcrefactor/robot-catalog*
