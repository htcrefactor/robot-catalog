# Locus Robotics Locus Origin

> Collaborative picking AMR with tote shelving that carries orders for warehouse associates in fulfillment centers.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=locus-robotics-locus-origin
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/locus-robotics-locus-origin.json
- Category: AMR
- Locomotion: Wheeled
- Manufacturer: Locus Robotics (United States)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 518 mm |
| Width | 579 mm |
| Height | 1,575 mm |
| Payload | 36 kg |
| Runtime | 14 h |
| Status | Commercial |
| Security certifications | SOC 2 Type II, SOC 3 |
| Sensors | Multi-sensor and camera-based navigation (details not published) |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Security and provenance

- Security certifications: SOC 2 Type II, SOC 3
- Maker source: [locusrobotics.com](https://locusrobotics.com/platform/security-compliance/)
- Maker source: [trust.locusrobotics.com](https://trust.locusrobotics.com/)
- Checked: 2026-12-19
- Maker wording: Locus Robotics states it maintains SOC 2 compliance and undergoes independent third-party audits; its trust center lists SOC 2 Type 2 and SOC 3 for the Locus autonomous mobile robot solution — company-level attestations recorded on each Locus record.

Only what the maker's own security or compliance page states. An empty value means the maker does not publish it, not that the robot is insecure; nothing here scores or ranks a robot, and the assembly country is never inferred from where the maker is headquartered.

## Battery and charging

- Full charge time: 50 min

Only battery and charging values the maker states are recorded here. Capacity is in Wh, full charge time in minutes (upper bound of a stated range), and a value the maker does not state is left out rather than estimated. Nothing is scored or ranked.

## Full spec sheet

29 values from 5 documents, checked against maker sources on 2026-11-19.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Manufacturer | Locus Robotics |  | [locusrobotics.com](https://locusrobotics.com/platform/locus-origin/) |
| Robot type | Collaborative autonomous mobile robot (AMR) for in-aisle order picking |  | [locusrobotics.com](https://locusrobotics.com/wp-content/uploads/2026/04/Locus-Origin-Datasheet-2026.pdf) |
| Datasheet | Locus Origin Datasheet V2 (2026) |  | [locusrobotics.com](https://locusrobotics.com/wp-content/uploads/2026/04/Locus-Origin-Datasheet-2026.pdf) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Dimensions | 22.2 x 20 x 58 in | 2026 datasheet; axes not labelled | [locusrobotics.com](https://locusrobotics.com/wp-content/uploads/2026/04/Locus-Origin-Datasheet-2026.pdf) |
| Dimensions (metric) | 563 x 511 x 1473.2 mm | datasheet prints the unit as "cm"; values are mm | [locusrobotics.com](https://locusrobotics.com/wp-content/uploads/2026/04/Locus-Origin-Datasheet-2026.pdf) |
| Dimensions | 20.4 x 22.8 x 62 in / 51.8 x 57.9 x 157.5 cm | product page technical specifications | [locusrobotics.com](https://locusrobotics.com/platform/locus-origin/) |
| Diameter | 22 in | listed as "22” diameter" | [robotmp.com](https://www.robotmp.com/locus-origin-amr-robot) |
| Height | 57.8 in |  | [robotmp.com](https://www.robotmp.com/locus-origin-amr-robot) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Maximum payload | 36 kg | 80 lb; CE certified to 36 kg / 80 lb | [locusrobotics.com](https://locusrobotics.com/platform/locus-origin/) |

### Terrain & Navigation Limits

| Spec | Value | Note | Source |
|---|---|---|---|
| Navigation | LiDAR and vision technology with Locus navigation software; multi-sensor and camera-based navigation |  | [robotmp.com](https://www.robotmp.com/locus-origin-amr-robot) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Runtime | 14 h | "up to 14 hours" / "14 hours per charge" | [locusrobotics.com](https://locusrobotics.com/platform/locus-origin/) |
| Operating time | 8 h | older product sheet: "8 hours typical operation before charging" | [files.even-logistics.com](https://files.even-logistics.com/production/users/uploads/LocusRobotics/solution/locusorigin/Origin-Product-Sheet.pdf?dm=1733235782) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charge time | 50 min | approximately 50 minutes to full charge | [locusrobotics.com](https://locusrobotics.com/platform/locus-origin/) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| Safety sensors | 8 sensors and cameras |  | [robotmp.com](https://www.robotmp.com/locus-origin-amr-robot) |
| Scanner | Integrated scanner | standard feature | [robotmp.com](https://www.robotmp.com/locus-origin-amr-robot) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| Orchestration software | LocusONE (with LocusIntelligence analytics); mixes Origin, Vector and Array robots |  | [locusrobotics.com](https://locusrobotics.com/platform/locus-origin/) |
| Integration | LocusONE integrates with WMS/WES/WCS via standard APIs and pre-built connectors |  | [locusrobotics.com](https://locusrobotics.com/resources/faq/) |

### Payload & Mounting

| Spec | Value | Note | Source |
|---|---|---|---|
| Container types | Tote arrays (patented), bulk bins, shipping cartons/boxes, multi-level shelving, workflow-specific configurations |  | [locusrobotics.com](https://locusrobotics.com/platform/locus-origin/) |
| Accessory port | Integrated on-board accessory port for accessories and peripherals |  | [robotmp.com](https://www.robotmp.com/locus-origin-amr-robot) |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Safety system | Multi-sensor and camera-based navigation |  | [locusrobotics.com](https://locusrobotics.com/platform/locus-origin/) |
| Certification | CE certified (European operations) |  | [locusrobotics.com](https://locusrobotics.com/platform/locus-origin/) |

### Controls & Operation

| Spec | Value | Note | Source |
|---|---|---|---|
| Workflows | Picking (discrete, batch, mixed-order) & order consolidation, putaway, replenishment, returns, sortation, multi-level mezzanine pick-and-pass, transport, cycle counting |  | [locusrobotics.com](https://locusrobotics.com/platform/locus-origin/) |
| Gamification | Optional gamification feature for worker goals/incentives |  | [robotmp.com](https://www.robotmp.com/locus-origin-amr-robot) |
| Infrastructure | No conveyors, safety fencing or major facility modifications required |  | [locusrobotics.com](https://locusrobotics.com/platform/locus-origin/) |

### Audio, Lights & HMI

| Spec | Value | Note | Source |
|---|---|---|---|
| User interface | iPad (tablet)-based onboard UI |  | [locusrobotics.com](https://locusrobotics.com/platform/locus-origin/) |
| UI languages | 40+ |  | [locusrobotics.com](https://locusrobotics.com/platform/locus-origin/) |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Deployment time | <90 days |  | [locusrobotics.com](https://locusrobotics.com/platform/locus-origin/) |
| Commercial model | Robots-as-a-Service (RaaS) subscription |  | [locusrobotics.com](https://locusrobotics.com/resources/faq/) |
| Installed base | 360+ fulfillment sites worldwide; 150+ customers |  | [locusrobotics.com](https://locusrobotics.com/platform/locus-origin/) |

## Documents

- [Locus Origin product page (Locus Robotics)](https://locusrobotics.com/platform/locus-origin/)
- [Locus Origin Datasheet V2 (2026, Locus Robotics PDF)](https://locusrobotics.com/wp-content/uploads/2026/04/Locus-Origin-Datasheet-2026.pdf)
- [Locus Origin Product Sheet (older edition, hosted by Even Logistics)](https://files.even-logistics.com/production/users/uploads/LocusRobotics/solution/locusorigin/Origin-Product-Sheet.pdf?dm=1733235782)
- [Locus Origin listing by Locus Robotics supplier store, Global Robot Marketplace](https://www.robotmp.com/locus-origin-amr-robot)
- [Locus Robotics FAQ](https://locusrobotics.com/resources/faq/)

## Notes

Checked 2026-11-19 on the maker page: 20.4x22.8x62 in (518x579x1575 mm), 36 kg payload, up to 14 h runtime, ~50 min charge, CE-certified all match. Maker publishes no weight or speed.

## Sources

- Official page: [locusrobotics.com](https://locusrobotics.com/platform/locus-origin/)
- [locusrobotics.com](https://locusrobotics.com/platform/security-compliance/)
- [trust.locusrobotics.com](https://trust.locusrobotics.com/)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-20). Source repository: https://github.com/htcrefactor/robot-catalog*
