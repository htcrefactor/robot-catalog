# NEURA Mobile Robots TROLLEY MOVE

> Narrow (405 mm wide) indoor AMR that picks up floor dollies carrying small load carriers with an integrated 260 kg lifting platform; laser natural-landmark navigation, VDA 5050 fleet support.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=neura-mobile-robots-trolley-move
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/neura-mobile-robots-trolley-move.json
- Category: AMR
- Locomotion: Wheeled
- Manufacturer: NEURA Mobile Robots (Germany)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 1,046 mm |
| Width | 405 mm |
| Height | 912 mm |
| Weight | 88 kg |
| Payload | 260 kg |
| Max speed | 1 m/s (3.6 km/h) |
| Runtime | 5.5 h |
| Battery | 1,502 Wh |
| Released | 2026 |
| Status | Commercial |
| Sensors | Safety laser scanner (front and rear), 2 stereo cameras (3D obstacle detection), Inductive dolly-detection sensor |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Fleet interoperability

- Fleet protocols: VDA 5050
- Maker source: [neura-mobile-robots.com](https://neura-mobile-robots.com/en/automated-guided-vehicles/trolley-move/)
- Maker wording: Maker product page and datasheet: fleet interface VDA 5050, stated for mixed-vendor fleets.

Only a fleet interface standard or an integration interface the maker states is recorded here. Marketing wording such as 'open' is not read as VDA 5050 support, and a robot whose maker states nothing keeps no block.

## Battery and charging

- Battery capacity (maker-stated): 1,502 Wh
- Battery chemistry: Li-ion
- Full charge time: 77 min

Only battery and charging values the maker states are recorded here. Capacity is in Wh, full charge time in minutes (upper bound of a stated range), and a value the maker does not state is left out rather than estimated. Nothing is scored or ranked.

## Environment & compliance

- ESD-safe: yes
- Maker wording: Maker datasheet: certifications CE and ESD; load-surface discharge resistance 10^4 to 10^9 ohm.
- Maker source: [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf)

Only ratings the maker states in its own datasheet, manual or product page are recorded here; a value the maker does not state is left out rather than inferred. Nothing is scored or ranked.

## Full spec sheet

40 values from 3 documents, checked against maker sources on 2026-12-13.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Manufacturer | NEURA Mobile Robots GmbH |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/en/automated-guided-vehicles/trolley-move/) |
| Country of origin | Germany | Hamburg | [pressebox.de](https://www.pressebox.de/pressemitteilung/neura-mobile-robots-gmbh/TROLLEY-MOVE-automatisiert-die-Montageversorgung/boxid/1324438) |
| Datasheet version | V1 / 17.11.2026 |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Length | 1,046 mm |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Width | 405 mm |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Height | 912 mm |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Weight | 88 kg | without load | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Speed forward | 1 m/s |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Positioning accuracy | < 100 mm | regular | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Positioning accuracy | ± 5 mm | fine positioning by optical guidance at pickup/drop-off points | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |

### Terrain & Navigation Limits

| Spec | Value | Note | Source |
|---|---|---|---|
| Gradient / slope forward | ≤ 2.5 % | ≤ 6 % with reduced load | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Navigation technology | Laser navigation using natural landmarks | no guide lines required | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Localisation and mapping | SLAM algorithm based on laser and odometry data |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Runtime | 330 min | up to 5.5 h | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Battery type | Lithium-ion |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Battery voltage | 51.8 V |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Battery capacity | 29 Ah |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Battery energy | 1,502 Wh |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Battery performance level | PL C |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charging time | 1.28 h | 1:17 h from 20 % to 80 % | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |

### Environment & Protection

| Spec | Value | Note | Source |
|---|---|---|---|
| Area of use | Indoor |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Temperature range | +5 to +40 °C |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Humidity | 5 to 85 % RH | non-condensing | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| Laser navigation sensor | Safety laser scanner (front) |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| 3D obstacle detection | 2 stereo cameras |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Dolly detection | Inductive safety sensor |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| Fleet software | NEURA Pulse Fleet |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |

### Connectivity & Interfaces

| Spec | Value | Note | Source |
|---|---|---|---|
| WLAN | IEEE 802.11 ac/a/b/g/n |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| WLAN security standards | 64/128-bit WEP, WPA, WPA2 Personal, WPA2 Enterprise |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Fleet interface | VDA 5050 | mixed-vendor fleets and compatible control systems | [neura-mobile-robots.com](https://neura-mobile-robots.com/en/automated-guided-vehicles/trolley-move/) |

### Payload & Mounting

| Spec | Value | Note | Source |
|---|---|---|---|
| Payload (lifting platform) | 260 kg |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Lifting platform (L x B x H) | 612 x 235 x 118 mm |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Lift stroke | 17 mm |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Max load dimensions (L x B x H) | 600 x 400 x 1200 mm | floor dolly with small load carriers | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Personnel protection | Safety laser scanner PL d, 1x front, 1x rear |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Certifications | CE; ESD |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Load-surface discharge resistance | 1 x 10^4 Ω ≤ Rv ≤ 1 x 10^9 Ω |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |

### Controls & Operation

| Spec | Value | Note | Source |
|---|---|---|---|
| Commissioning | Plug & Go, < 3 h, no programming | map by manual drive, set stations, link virtual routes, start fleet | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |
| Order triggering | Tablet, or automatically from MES, ERP or PLC |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/en/automated-guided-vehicles/trolley-move/) |

### Audio, Lights & HMI

| Spec | Value | Note | Source |
|---|---|---|---|
| Touchscreen display | 10.1" (25.7 cm), 1280 x 800, 16:10 |  | [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf) |

## Documents

- [TROLLEY MOVE datasheet V1 (17.11.2026, DE)](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf)
- [TROLLEY MOVE product page (EN)](https://neura-mobile-robots.com/en/automated-guided-vehicles/trolley-move/)
- [NEURA press release, 10 Dec 2026](https://www.pressebox.de/pressemitteilung/neura-mobile-robots-gmbh/TROLLEY-MOVE-automatisiert-die-Montageversorgung/boxid/1324438)

## Notes

Series production started and first units are being delivered (NEURA press release, 10 Dec 2026); datasheet V1 dated 17 Nov 2026. Speed is forward speed; runtime is "up to 5.5 h".

## Sources

- Official page: [neura-mobile-robots.com](https://neura-mobile-robots.com/en/automated-guided-vehicles/trolley-move/)
- [neura-mobile-robots.com](https://neura-mobile-robots.com/wp-content/uploads/2026/11/nmr-trolley-move-datenblatt-de-a4-20261117.pdf)
- [pressebox.de](https://www.pressebox.de/pressemitteilung/neura-mobile-robots-gmbh/TROLLEY-MOVE-automatisiert-die-Montageversorgung/boxid/1324438)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-26). Source repository: https://github.com/htcrefactor/robot-catalog*
