# Hikrobot Q8-2000A

> Hikrobot's heavy-duty latent mobile robot that lifts and carries loads up to 2 t, e.g. pallets and fixtures in automotive plants.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=hikrobot-q8-2000a
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/hikrobot-q8-2000a.json
- Category: AGV
- Locomotion: Wheeled
- Manufacturer: Hikrobot (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Payload | 2,000 kg |
| Status | Commercial |
| Security certifications | IEC 62443-4-1 |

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

Heavy latent lifting AMR. Model is listed on Hikrobot's LMR page (JS tabs; confirmed via search excerpt) and has a section in Hikrobot's LMR wiki. Only maker-stated figures seen are from a Hikrobot-authored automotive solution brochure (search excerpt): rated load 2,000 kg, run time 6-8 h, running speed ~1 m/s. Widely repeated distributor spec (1523x1150x327 mm, 550 kg, 940 mm/s, 100 mm hydraulic lift, 8 h, <=1.5 h charge) not confirmed on an opened maker page - left out; note 0.94 m/s vs maker '1 m/s' rounding. Re-checked 2026-11-17: Hikrobot's LMR wiki has a Q8-2000A section (index page opened), but its '技术规格' link is broken (Page Not Found) and the 3D product page still renders its tabs by JS, so no model-specific maker spec table could be read. Widely repeated distributor table (1523x1150x327 mm, 550 kg, 2000 kg, 940 mm/s, 100 mm hydraulic lift, 8 h, <=1.5 h charge) is NOT maker-verified and stays out of the fields; payload 2000 kg remains from the maker automotive brochure.

## Sources

- Official page: [hikrobotics.com](https://www.hikrobotics.com/en/mobilerobot/LMR)
- [hikrobotics.com](http://www.hikrobotics.com/en/mobilerobot/LMR)
- [wiki-lmr.rms.hikrobotics.com](https://wiki-lmr.rms.hikrobotics.com/zh/AMR/LMR/Q8/Q8-2000-content)
- [media.rms.hikrobotics.com](https://media.rms.hikrobotics.com/control/vda5050/%E7%A7%BB%E5%8A%A8%E6%9C%BA%E5%99%A8%E4%BA%BA%E8%AE%BE%E5%A4%87%E6%8E%A5%E5%85%A5%E8%A7%84%E8%8C%83.pdf)
- [hikrobotics.com](https://www.hikrobotics.com/en/mobilerobot/software/)
- [hikrobotics.com](https://www.hikrobotics.com/en/news/newsdetail/?id=71)

Listed by these directories (discovery only, never used as a spec source):

- [data.robo2u.com](https://data.robo2u.com/robots/hikrobot-q8-2000a)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-19). Source repository: https://github.com/htcrefactor/robot-catalog*
