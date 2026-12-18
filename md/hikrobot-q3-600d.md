# Hikrobot Q3-600D

> Hikrobot latent mobile robot that drives under racks or carts, lifts 600 kg by 60 mm and transports them in factories and warehouses.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=hikrobot-q3-600d
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/hikrobot-q3-600d.json
- Category: AGV
- Locomotion: Wheeled
- Manufacturer: Hikrobot (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Length | 950 mm |
| Width | 650 mm |
| Height | 250 mm |
| Weight | 134 kg |
| Payload | 600 kg |
| Max speed | 2 m/s (7.2 km/h) |
| Runtime | 8 h |
| Status | Commercial |
| Security certifications | IEC 62443-4-1 |
| Sensors | Front laser scanner, Front/rear bumper strip, E-stop button, QR / 2D code, L-SLAM, V-SLAM navigation |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Fleet interoperability

- Fleet protocols: VDA 5050 v2
- Integration interfaces: MQTT, WMS connector
- Maker source: [media.rms.hikrobotics.com](https://media.rms.hikrobotics.com/control/vda5050/%E7%A7%BB%E5%8A%A8%E6%9C%BA%E5%99%A8%E4%BA%BA%E8%AE%BE%E5%A4%87%E6%8E%A5%E5%85%A5%E8%A7%84%E8%8C%83.pdf)
- Maker source: [hikrobotics.com](https://www.hikrobotics.com/en/mobilerobot/software/)
- Maker wording: Hikrobot's own 'Mobile robot device access specification' (document dated 2026-11-06) states that its protocol is based on VDA 5050 version 2.0.0 over MQTT 3.1.1 (topic VDA/V2.0.0/HikRobot/<serial>/…). The software page states that RCS-2000 docks with WMS, MES and ERP systems.

Only a fleet interface standard or an integration interface the maker states is recorded here. Marketing wording such as 'open' is not read as VDA 5050 support, and a robot whose maker states nothing keeps no block.

## Security and provenance

- Security certifications: IEC 62443-4-1
- Maker source: [hikrobotics.com](https://www.hikrobotics.com/en/news/newsdetail/?id=71)
- Checked: 2026-12-19
- Maker wording: Hikrobot achieved IEC 62443-4-1 certification for its secure product development lifecycle (announced 28 May 2025); Hikrobot also announced that its iWMS and RCS software are certified to IEC 62443-4-2 SL3 — company-level certificates recorded on each Hikrobot record.

Only what the maker's own security or compliance page states. An empty value means the maker does not publish it, not that the robot is insecure; nothing here scores or ranks a robot, and the assembly country is never inferred from where the maker is headquartered.

## Full spec sheet

The full spec sheet for this robot is still being researched; the catalog core fields above are every value recorded so far.

## Notes

Model-specific maker page opened 2026-11-17: Hikrobot's own LMR wiki page 'Q3-600D 主推车型技术参数' (no longer snippet-only). Maker-stated: 950x650x250 mm, 134 kg, rated load 600 kg, lift 60 mm electric (20 mm/s), platform 850x600 mm, ground clearance 25 mm, differential drive, rated speed 2.0 m/s empty / 1.8 m/s loaded, rotation 200/100 deg/s, positioning +/-10 mm / +/-1 deg, 3 deg slope, front laser + front/rear bumper + e-stop, QR/L-SLAM navigation, LiFePO4 48 V (1500 cycles), 8 h runtime at rated duty, charge <=1.5 h, rear charging, WiFi, touch screen. Distributor sheets list 132 kg and 9 h; maker page 134 kg / 8 h stored. Category note: natural-feature (L-SLAM/V-SLAM) navigation option makes 'AMR' arguably better than 'AGV'.

## Sources

- Official page: [wiki-lmr.rms.hikrobotics.com](https://wiki-lmr.rms.hikrobotics.com/zh/AMR/LMR/Q3/Product-Introduction/Quick-Start/Introduction-to-the-Product/Q3-600D-parameters)
- [hikrobotics.com](http://www.hikrobotics.com/en/mobilerobot/LMR)
- [media.rms.hikrobotics.com](https://media.rms.hikrobotics.com/control/vda5050/%E7%A7%BB%E5%8A%A8%E6%9C%BA%E5%99%A8%E4%BA%BA%E8%AE%BE%E5%A4%87%E6%8E%A5%E5%85%A5%E8%A7%84%E8%8C%83.pdf)
- [hikrobotics.com](https://www.hikrobotics.com/en/mobilerobot/software/)
- [hikrobotics.com](https://www.hikrobotics.com/en/news/newsdetail/?id=71)

Listed by these directories (discovery only, never used as a spec source):

- [data.robo2u.com](https://data.robo2u.com/robots/hikrobot-q3-600d)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-19). Source repository: https://github.com/htcrefactor/robot-catalog*
