# KUKA KMP 1500

> Omnidirectional (Mecanum omniMove) 1.5 t platform that navigates freely to move products through flexible production.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=kuka-kmp-1500
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/kuka-kmp-1500.json
- Category: AMR
- Locomotion: Wheeled
- Manufacturer: KUKA (Germany)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 2,000 mm |
| Width | 800 mm |
| Height | 470 mm |
| Weight | 711 kg |
| Payload | 1,500 kg |
| Max speed | 1 m/s (3.6 km/h) |
| Wheel diameter | 310 mm |
| Runtime | 4 h |
| Battery | 4,992 Wh |
| Status | Commercial |
| Sensors | Integrated safety laser scanners |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Battery and charging

- Full charge time: 60 min
- Dock type: charging contact plate

Only battery and charging values the maker states are recorded here. Capacity is in Wh, full charge time in minutes (upper bound of a stated range), and a value the maker does not state is left out rather than estimated. Nothing is scored or ranked.

## Korean documentation and support

- Documentation languages (ISO 639-1): en, ko
- Documentation source: [kuka.com](https://www.kuka.com/ko-kr/)
- Documentation source: [kuka.com](https://www.kuka.com/en-de)
- Korean distributor: 쿠카로보틱스코리아 (KUKA Robotics Korea Co., Ltd.) https://www.kuka.com/ko-kr/
- Distributor source: [kuka.com](https://www.kuka.com/ko-kr/)
- Korean support contact: [kuka.com](https://www.kuka.com/ko-kr/%ec%84%9c%eb%b9%84%ec%8a%a4/%ea%b3%a0%ea%b0%9d-%ec%84%9c%eb%b9%84%ec%8a%a4-%ec%97%b0%eb%9d%bd%ec%b2%98)

Only official maker pages, or the official Korean distributor the maker names, are recorded here: the ISO 639-1 languages of the official documentation, the distributor and the Korean support contact page. No distributor is rated, scored or ranked, and a value the maker does not state is left out.
## Official downloads

- datasheet · en — [KUKA AMR product brochure (PDF)](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf)
- other · en — [KMP 1500 product presentation (PDF)](https://www.kuka.com/-/media/kuka-corporate/documents/products/20160616_productpresentation_kmp-1500_en.pdf)

Only documents the maker publishes on its own site, documentation site or repository are listed here. A mirror, reseller or community copy is never linked, and a robot whose maker publishes none has no list rather than a guessed link.

## Full spec sheet

45 values from 3 documents, checked against maker sources on 2026-11-04.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Model | KMP 1500-3 omniMove |  | [my.kuka.com](https://my.kuka.com/s/product/kmp-15003-omnimove/01t1i000001WxgqAAC?language=en_US) |
| Article number | 367528 |  | [my.kuka.com](https://my.kuka.com/s/product/kmp-15003-omnimove/01t1i000001WxgqAAC?language=en_US) |
| Robot type | Autonomous omnidirectional mobile platform |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Length | 2,000 mm | with scanners | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |
| Width | 800 mm |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |
| Height | 470 mm |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |
| Weight | 711 kg | base; 935 kg with lifting system and battery system extender | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |
| Weight | 341 kg | as listed on KUKA shop page for KMP 1500-3 | [my.kuka.com](https://my.kuka.com/s/product/kmp-15003-omnimove/01t1i000001WxgqAAC?language=en_US) |
| Wheel diameter | 310 mm |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Rated payload | 1,500 kg |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |
| Velocity straight ahead | 1 m/s | max. | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |
| Velocity diagonally and sideways | 0.56 m/s | max. | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |
| Drive | KUKA omniMove Mecanum wheels (4 omnidirectional wheels); moves in any direction from standstill |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |
| Positioning accuracy | ±5 mm |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |

### Terrain & Navigation Limits

| Spec | Value | Note | Source |
|---|---|---|---|
| Navigation | KUKA.NavigationSolution: SLAM using safety laser scanners and wheel sensors, no artificial markings; virtual tracks |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |
| Localization accuracy | average < 1.3 mm; 95% of measurements < 3 mm | long-term test, aerospace project (2016 presentation) | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/documents/products/20160616_productpresentation_kmp-1500_en.pdf) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Battery capacity | 52 Ah | 96 V; at least 4 hours | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |
| Battery voltage | 96 V |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |
| Operating time | at least 4 h | standard battery | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |
| Battery system extender (optional) | 104 Ah / 96 V (at least 8 hours); charging time 2 hours; +80 kg |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |
| Maximum operating time | 8 h |  | [my.kuka.com](https://my.kuka.com/s/product/kmp-15003-omnimove/01t1i000001WxgqAAC?language=en_US) |
| Battery options | Lead acid; lithium-ion; hybrid with PowerCaps | 2016 sales concept | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/documents/products/20160616_productpresentation_kmp-1500_en.pdf) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charging time | 1 hour | standard battery | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |
| Charging | Via direct cable or floor charging contact plate (96 VDC) |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/documents/products/20160616_productpresentation_kmp-1500_en.pdf) |
| Charger supply | 3-phase 480 V (100 A) | 2016 prototype charging concept; 100 A charger included, 200 A optional | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/documents/products/20160616_productpresentation_kmp-1500_en.pdf) |

### Environment & Protection

| Spec | Value | Note | Source |
|---|---|---|---|
| Protection rating (IEC 60529) | IP54 |  | [my.kuka.com](https://my.kuka.com/s/product/kmp-15003-omnimove/01t1i000001WxgqAAC?language=en_US) |
| Ambient temperature during operation | 5 to 40 °C | 278 K to 313 K | [my.kuka.com](https://my.kuka.com/s/product/kmp-15003-omnimove/01t1i000001WxgqAAC?language=en_US) |
| Ambient temperature during storage/transport | 5 to 45 °C | 278 K to 318 K | [my.kuka.com](https://my.kuka.com/s/product/kmp-15003-omnimove/01t1i000001WxgqAAC?language=en_US) |
| Air humidity during operation | 5–95 % |  | [my.kuka.com](https://my.kuka.com/s/product/kmp-15003-omnimove/01t1i000001WxgqAAC?language=en_US) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| Safety laser scanners | 2 × SICK S300 Professional | 2016 product presentation | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/documents/products/20160616_productpresentation_kmp-1500_en.pdf) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| Controller OS | KUKA Sunrise.OS (Sunrise controller) |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/documents/products/20160616_productpresentation_kmp-1500_en.pdf) |
| Programming | Java (Eclipse-based development environment, modular Java API) |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |
| Development environment | KUKA Sunrise.Workbench |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/documents/products/20160616_productpresentation_kmp-1500_en.pdf) |

### Connectivity & Interfaces

| Spec | Value | Note | Source |
|---|---|---|---|
| WLAN | 2.4 or 5 GHz | 2016 sales concept | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/documents/products/20160616_productpresentation_kmp-1500_en.pdf) |

### Payload & Mounting

| Spec | Value | Note | Source |
|---|---|---|---|
| Lifting system (optional): lift table height | max. 200 mm |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |
| Lifting speed | max. 50 mm/s |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |
| Lifting system weight | +144 kg |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Sound level | 75 dB(A) |  | [my.kuka.com](https://my.kuka.com/s/product/kmp-15003-omnimove/01t1i000001WxgqAAC?language=en_US) |
| Emergency stops | 2 E-stops on vehicle + wireless joystick with integrated safe E-stop | 2016 presentation | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/documents/products/20160616_productpresentation_kmp-1500_en.pdf) |
| Safety fields | Protective safety fields and warning fields |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/documents/products/20160616_productpresentation_kmp-1500_en.pdf) |

### Controls & Operation

| Spec | Value | Note | Source |
|---|---|---|---|
| Operating device | SmartPad or wireless joystick |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/documents/products/20160616_productpresentation_kmp-1500_en.pdf) |

### Audio, Lights & HMI

| Spec | Value | Note | Source |
|---|---|---|---|
| Signals | LED-sound buzzer; turn light signals |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/documents/products/20160616_productpresentation_kmp-1500_en.pdf) |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Availability | Discontinued (per KUKA shop) |  | [my.kuka.com](https://my.kuka.com/s/product/kmp-15003-omnimove/01t1i000001WxgqAAC?language=en_US) |
| Supplied accessories | Radio control unit; floor charging contact plate; brake release device |  | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf) |
| Hardware options | 16 IO interface (wired or wireless, safe/unsafe); RFID load detection; lifting system; cup & cone (rough/fine); conveyor; object detection and tracking | 2016 sales concept | [kuka.com](https://www.kuka.com/-/media/kuka-corporate/documents/products/20160616_productpresentation_kmp-1500_en.pdf) |

## Documents

- [AMR – Autonomous mobile robotics brochure (KUKA Nordic)](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf)
- [KMP 1500-3 omniMove product page (my.KUKA shop)](https://my.kuka.com/s/product/kmp-15003-omnimove/01t1i000001WxgqAAC?language=en_US)
- [KMP 1500 product presentation, 16.06.2016 (KUKA)](https://www.kuka.com/-/media/kuka-corporate/documents/products/20160616_productpresentation_kmp-1500_en.pdf)

## Notes

Checked 2026-11-19 against KUKA documents: 1,500 kg omniMove platform values match. official_url now points to the KUKA product page instead of the home page.

## Sources

- Official page: [my.kuka.com](https://my.kuka.com/s/product/kmp-15003-omnimove/01t1i000001WxgqAAC?language=en_US)
- [kuka.com](https://www.kuka.com/-/media/kuka-corporate/countries/nordic/documents/amr---autonomous-mobile-robotics.pdf)
- [kuka.com](https://www.kuka.com/ko-kr/)
- [kuka.com](https://www.kuka.com/-/media/kuka-corporate/documents/products/20160616_productpresentation_kmp-1500_en.pdf)
- [kuka.com](https://www.kuka.com/en-de)
- [kuka.com](https://www.kuka.com/ko-kr/%ec%84%9c%eb%b9%84%ec%8a%a4/%ea%b3%a0%ea%b0%9d-%ec%84%9c%eb%b9%84%ec%8a%a4-%ec%97%b0%eb%9d%bd%ec%b2%98)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-23). Source repository: https://github.com/htcrefactor/robot-catalog*
