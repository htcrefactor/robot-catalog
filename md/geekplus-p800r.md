# Geek+ (Beijing Geekplus Technology) P800R

> Shelf-to-person lifting robot that drives under racks on a floor QR-code grid and brings them to pickers (2.0 m/s loaded).

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=geekplus-p800r
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/geekplus-p800r.json
- Category: AGV
- Locomotion: Wheeled
- Manufacturer: Geek+ (Beijing Geekplus Technology) (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 1,095 mm |
| Width | 830 mm |
| Height | 195 mm |
| Weight | 142 kg |
| Payload | 1,000 kg |
| Max speed | 2.3 m/s (8.3 km/h) |
| Max step height | 2 mm |
| Battery | 1,426 Wh |
| Status | Commercial |
| Security certifications | ISO/IEC 27001 |
| Sensors | Downward vision for QR-code grid navigation, Inertial navigation, LiDAR obstacle detection, Optional visual obstacle detection |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Security and provenance

- Security certifications: ISO/IEC 27001
- Maker source: [geekplus.com](https://www.geekplus.com/hubfs/Geekplus%20ISO%20statement.pdf?hsLang=en)
- Checked: 2026-12-19
- Maker wording: Geekplus operates an Information Security Management System certified to ISO/IEC 27001:2022 by BSI (certificate IS 829404, effective 23 June 2025 to 22 June 2028) — a company-level certificate recorded on each Geekplus record.

Only what the maker's own security or compliance page states. An empty value means the maker does not publish it, not that the robot is insecure; nothing here scores or ranks a robot, and the assembly country is never inferred from where the maker is headquartered.

## Battery and charging

- Battery chemistry: Li-ion
- Opportunity charging: yes

Only battery and charging values the maker states are recorded here. Capacity is in Wh, full charge time in minutes (upper bound of a stated range), and a value the maker does not state is left out rather than estimated. Nothing is scored or ranked.

## Full spec sheet

35 values from 3 documents, checked against maker sources on 2026-11-04.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Robot type | Shelf-to-person picking robot (lifts and carries mobile shelves) |  | [geekplus.com](https://www.geekplus.com/technology/p-series-robots?hsLang=en) |
| Variants | Regular version (195 mm); thicker version for PopPick (275 mm); P800R V6 listed on site |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Length | 1,095 mm |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Width | 830 mm |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Height | 195 mm | regular version; 275 mm thicker PopPick version | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Weight | 142 kg |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Weight (including battery) | 165 kg | Geek+ Japan spec page | [geekplus.jp](https://www.geekplus.jp/service/products/picking/spec) |
| Rotation diameter | 1,095 mm |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Payload capacity | 1,000 kg |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Stop accuracy | ≤ ±10 mm, ±1° | geometric centre of vehicle body | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Maximum travel speed | 2.3 m/s | no load | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Maximum speed with full load | 2 m/s |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |

### Terrain & Navigation Limits

| Spec | Value | Note | Source |
|---|---|---|---|
| Navigation system | Inertia + QR code visual navigation |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Floor flatness | Height difference ≤ 8 mm within 2 m² |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Step | 2 mm | ≤ | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Ditch width | 5 mm | ≤ | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Battery type | Wide-temperature lithium battery |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Battery voltage | 51.1 VDC | 27.9 Ah; Japan page lists DC 50.96 V, 28 Ah | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Battery capacity | 27.9 Ah |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Battery cycle life | > 3 years |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charging time | 10 minutes charge for 1.5–2 hours of work |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Charge-discharge ratio | 1:8 to 1:10 | plus one standby charging station | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |

### Environment & Protection

| Spec | Value | Note | Source |
|---|---|---|---|
| Operating temperature | −10 to 45 °C | Japan page: 0–40 °C (excluding charging) | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Humidity | 10–95% non-condensing at ≥5 °C; 10–40% at <5 °C |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| Obstacle detection | LiDAR obstacle detection; optional visual detection (-EWE/-EWS versions) |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Bumper | 1 bumper strip (front and rear) |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| Software | Geekplus Software Suite: RMS, WES, IOP, G-Studio, G-Service, System Portal; open interfaces |  | [geekplus.com](https://www.geekplus.com/technology/p-series-robots?hsLang=en) |

### Connectivity & Interfaces

| Spec | Value | Note | Source |
|---|---|---|---|
| Communication | Wi-Fi 2.4G/5G, IEEE 802.11 b/g/n |  | [geekplus.jp](https://www.geekplus.jp/service/products/picking/spec) |

### Payload & Mounting

| Spec | Value | Note | Source |
|---|---|---|---|
| Maximum lift height | 55 mm |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Lift time | 4 s | minimum | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Standard container size | 1220 × 1020 mm shelf |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Shelf size range for maximum load | 1020 × 1020 to 1250 × 1250 mm | printed as '11250×1250' in spec sheet | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Minimum shelf inside diameter | 930 mm |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |
| Shelf bottom height | 215 mm |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Emergency stop | 1 emergency stop button (front and rear) |  | [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf) |

## Documents

- [P-Series robots spec sheet (Geek+)](https://www.geekplus.com/hubfs/P-series.pdf)
- [P-Series robots page (Geek+)](https://www.geekplus.com/technology/p-series-robots?hsLang=en)
- [Picking system spec page (Geek+ Japan)](https://www.geekplus.jp/service/products/picking/spec)

## Notes

Checked 2026-11-19 against the maker P-series datasheet: 1095x830x195 mm (regular), 142 kg, 1,000 kg, 2.3 m/s no-load / 2.0 m/s loaded, DC51.1V 27.9Ah battery (1,426 Wh derived from V x Ah) all match.

## Sources

- Official page: [geekplus.com](https://www.geekplus.com/technology-detail-page/p-series)
- [geekplus.com](https://www.geekplus.com/hubfs/P-series.pdf)
- [geekplus.com](https://www.geekplus.com/hubfs/Geekplus%20ISO%20statement.pdf?hsLang=en)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-20). Source repository: https://github.com/htcrefactor/robot-catalog*
