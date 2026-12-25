# Reeman Hammer Counterbalanced Autonomous Forklift 2.0

> Counterbalanced autonomous pallet forklift with 3D pallet recognition, quick-change battery and automatic charging.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=reeman-hammer-counterbalanced-autonomous-forklift-2
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/reeman-hammer-counterbalanced-autonomous-forklift-2.json
- Category: AMR
- Locomotion: Wheeled
- Manufacturer: Reeman (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Payload | 1,200 kg |
| Min turning radius | 1,130 mm |
| Status | Commercial |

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
- Maker source: [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift)

Only ratings the maker states in its own datasheet, manual or product page are recorded here; a value the maker does not state is left out rather than inferred. Nothing is scored or ranked.

## Full spec sheet

37 values from 2 documents, checked against maker sources on 2026-12-15.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Model | CBOT12F |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Overall length | 2,381 mm | body | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Overall width | 910 mm | body | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Overall height | 1,899 mm | body | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Weight | 1,500 kg | including battery; reemanbot.com HAMMER (Gen 1) page lists 1400 kg for the original; third-party sheets cite 1400–1500 kg | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Ground clearance | 80 mm |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Max payload | 1.2 t | Load capacity | [reemanrobot.com](https://www.reemanrobot.com/forklift/stackman-1200-autonomous-forklift-trucks.html) |
| Minimum turning radius | 1.13 m | Compact turning radius | [reemanrobot.com](https://www.reemanrobot.com/forklift/stackman-1200-autonomous-forklift-trucks.html) |
| Top speed | 1.5 km/h | maker page lists km/h; launch news says 1.5 m/s - conflict | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Positioning accuracy | 5 mm | ±; Reeman launch news of Oct 2025 said ±10 mm | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Tires | Polyurethane wheels |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Wheels | 2 / 2 / 1 |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Max payload | 1,200 kg | load centre 500 mm per reseller sheets | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Minimum turning radius | 1,128 mm |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |

### Terrain & Navigation Limits

| Spec | Value | Note | Source |
|---|---|---|---|
| Navigation | Laser SLAM | reflector-free | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Gradient / slope forward | 5 % | full/empty load | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Swappable battery | yes | Quick-change battery; automatic charging | [reemanrobot.com](https://www.reemanrobot.com/forklift/stackman-1200-autonomous-forklift-trucks.html) |
| Battery type | LiFePO4 |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Battery voltage | 48 V |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Battery capacity | 100 Ah | charging line says "4 hours/120ah" | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Runtime per charge | 8 h |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Run time (full payload) | 6 h |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charging time | 4 h |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Charging | Manual battery change / automatic charging |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| Pallet detection | 3D pallet recognition |  | [reemanrobot.com](https://www.reemanrobot.com/forklift/stackman-1200-autonomous-forklift-trucks.html) |
| LiDAR minimum detection distance | 60 m | single-line | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |

### Payload & Mounting

| Spec | Value | Note | Source |
|---|---|---|---|
| Maximum lift height | 2.5 m | Lifting height | [reemanrobot.com](https://www.reemanrobot.com/forklift/stackman-1200-autonomous-forklift-trucks.html) |
| Fork dimensions | 1070 / 100 / 35 mm |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Lifting speed | 55 / 70 mm/s |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Maximum lift height | 2,500 mm |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Standards (AMR) | ISO 3691-4 | stated on maker page | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |

### Other

| Spec | Value | Note | Source |
|---|---|---|---|
| Travel speed (full load) | 1.2 km/h |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Mapping capacity | 40,000 m² |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Minimum aisle width | 1.6 m |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Drive motor power | 1 kW |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Lifting motor power | 2.2 kW |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |
| Driver ear noise | <70 dB(A) |  | [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift) |

## Documents

- [Reeman Hammer Counterbalanced Autonomous Forklift 2.0 page](https://www.reemanrobot.com/forklift/stackman-1200-autonomous-forklift-trucks.html)
- [Reeman HAMMER 2.0 product page (reemanbot.com)](https://reemanbot.com/products/hammer-2-autonomous-forklift)

## Notes

Maker page states 1.2 t load capacity, 2.5 m lifting height and 1.13 m turning radius (page file name stackman-1200).

## Sources

- Official page: [reemanrobot.com](https://www.reemanrobot.com/forklift/stackman-1200-autonomous-forklift-trucks.html)
- [reemanbot.com](https://reemanbot.com/products/hammer-2-autonomous-forklift)

Listed by these directories (discovery only, never used as a spec source):

- [botupyourlife.com](https://botupyourlife.com/en/robots/reeman-hammer-counterbalanced-autonomous-forklift-2-0/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-26). Source repository: https://github.com/htcrefactor/robot-catalog*
