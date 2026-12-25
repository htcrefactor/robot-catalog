# Reeman X-ant Autonomous Forklift

> Compact autonomous forklift with 2-ton capacity, laser SLAM navigation and elevator capability for confined spaces.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=reeman-x-ant-autonomous-forklift
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/reeman-x-ant-autonomous-forklift.json
- Category: AMR
- Locomotion: Wheeled
- Manufacturer: Reeman (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Payload | 2,000 kg |
| Min turning radius | 1,448 mm |
| Status | Commercial |
| Sensors | 360° stereo vision, 50 m single-line LiDAR, 3D obstacle-avoidance camera, Industrial pallet detection |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Battery and charging

- Battery chemistry: LiFePO4
- Swappable battery: yes
- Auto-dock: yes
- Dock type: charging dock

Only battery and charging values the maker states are recorded here. Capacity is in Wh, full charge time in minutes (upper bound of a stated range), and a value the maker does not state is left out rather than estimated. Nothing is scored or ranked.

## Environment & compliance

- Operating noise: 70 dB
- Maker wording: Maker page: driver ear noise <70 dB(A).
- Maker source: [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift)

Only ratings the maker states in its own datasheet, manual or product page are recorded here; a value the maker does not state is left out rather than inferred. Nothing is scored or ranked.

## Full spec sheet

39 values from 2 documents, checked against maker sources on 2026-12-16.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Model | X-ant Autonomous Forklift (300KG) | Title as printed on the page | [reemanrobot.com](https://www.reemanrobot.com/forklift/x-ant-autonomous-forklift.html) |
| Model | JBOT20F |  | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Weight (with battery) | 300 kg |  | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Overall length | 1,630 mm |  | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Overall width | 695 mm |  | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Overall height | 1,790 mm |  | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Wheel size | 230 x 75 mm | Front wheels | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Wheel size | 80 x 70 mm | Rear wheels | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Wheel size | 100 x 50 mm | Auxiliary wheel | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Max payload | 2 t | 2-ton load capacity | [reemanrobot.com](https://www.reemanrobot.com/forklift/x-ant-autonomous-forklift.html) |
| Minimum turning radius | 1,448 mm | In-place rotation | [reemanrobot.com](https://www.reemanrobot.com/forklift/x-ant-autonomous-forklift.html) |
| Drive | Electric steering and AC servo motor |  | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Max payload | 2,000 kg | Maximum load capacity | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Tires | Polyurethane (bearing/drive/auxiliary wheels) |  | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Wheels | 1 front / 2 rear / 4 drive |  | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Travel speed, loaded | 1 m/s | Full load | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Top speed | 1.5 m/s | Empty | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |

### Terrain & Navigation Limits

| Spec | Value | Note | Source |
|---|---|---|---|
| Max gradient | 5 % | Climbing, full/empty load | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Mapping capacity | 40,000 m² | Up to 40,000 m² navigation mapping | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Battery type | Lithium iron phosphate (LiFePO4) |  | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Battery voltage | 48 V |  | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Battery capacity | 30 Ah | Product page table; Reeman news items of Apr-Aug 2026 quote 60 Ah / 100 Ah for the same model | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Runtime per charge | 480 min | No load (rated) | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Runtime per charge | 360 min | Full load (rated) | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Drive motor power | 1.2 kW |  | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Lifting motor power | 0.8 kW |  | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charging | Manual battery swap and automatic charging |  | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| LiDAR | 50 m single-line LiDAR | Real-time laser SLAM navigation | [reemanrobot.com](https://www.reemanrobot.com/forklift/x-ant-autonomous-forklift.html) |
| 3D depth sensor | 3D obstacle-avoidance camera; 360° stereo vision |  | [reemanrobot.com](https://www.reemanrobot.com/forklift/x-ant-autonomous-forklift.html) |
| Pallet detection | Industrial-grade pallet detection; automatic pallet pickup with no coding |  | [reemanrobot.com](https://www.reemanrobot.com/forklift/x-ant-autonomous-forklift.html) |
| LiDAR range | 50 m | Single-line LiDAR; the page's own text also says 60 m | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |

### Payload & Mounting

| Spec | Value | Note | Source |
|---|---|---|---|
| Fork dimensions | 1085 x 163 x 75 mm | Pallet fork size (length/width/height) | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Lift stroke | 550 mm | Fork lift height | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Minimum fork height | 195 mm |  | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Lifting speed | 60 mm/s | Full load | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Lifting speed | 80 mm/s | Empty | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Anti-collision | Front bumper safety collision edge contact |  | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |
| Brake mode | Electronic deceleration |  | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |

### Other

| Spec | Value | Note | Source |
|---|---|---|---|
| Driver ear noise | <70 dB(A) | Per DIN 12053 | [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift) |

## Documents

- [Reeman X-ant Autonomous Forklift page](https://www.reemanrobot.com/forklift/x-ant-autonomous-forklift.html)
- [Reeman X-ant JBOT20F product page (spec table)](https://reemanbot.com/products/x-ant-autonomous-forklift)

## Notes

Maker page title reads "X-ant Autonomous Forklift (300KG)"; the 300 kg is not labelled as weight, so weight_kg stays empty. 2-ton load capacity, 1,448 mm turning radius.

## Sources

- Official page: [reemanrobot.com](https://www.reemanrobot.com/forklift/x-ant-autonomous-forklift.html)
- [reemanbot.com](https://reemanbot.com/products/x-ant-autonomous-forklift)

Listed by these directories (discovery only, never used as a spec source):

- [botupyourlife.com](https://botupyourlife.com/en/robots/reeman-x-ant-autonomous-forklift/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-26). Source repository: https://github.com/htcrefactor/robot-catalog*
