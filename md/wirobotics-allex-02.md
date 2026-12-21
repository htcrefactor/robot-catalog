# WIRobotics ALLEX-02

> Mobile humanoid platform: redesigned ALLEX upper body on a four-wheel-drive, four-wheel-steer omnidirectional base with adjustable lower-body height (floor to 2 m+); 52 DoF, gravity-compensated so it holds posture without power.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=wirobotics-allex-02
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/wirobotics-allex-02.json
- Category: Humanoid
- Locomotion: Wheeled
- Manufacturer: WIRobotics (South Korea)
- Verification: unconfirmed — no maker source found yet

## Core specs

| Field | Value |
|---|---|
| Height | 1,800 mm |
| Weight | 120 kg |
| Max speed | 1.5 m/s (5.4 km/h) |
| Wheels | 4 |
| Degrees of freedom | 52 |
| Released | 2026 |
| Status | Pre-order |
| Sensors | Stereo RGB-D camera (head), ToF depth camera (head), 3x 2D LiDAR (mobile base), 6-axis IMU |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Korean documentation and support

- Documentation languages (ISO 639-1): en, ko
- Documentation source: [corp.wirobotics.com](https://corp.wirobotics.com/ko)
- Documentation source: [corp.wirobotics.com](https://corp.wirobotics.com/en)
- Korean support contact: [corp.wirobotics.com](https://corp.wirobotics.com/ko/contact-us)

Only official maker pages, or the official Korean distributor the maker names, are recorded here: the ISO 639-1 languages of the official documentation, the distributor and the Korean support contact page. No distributor is rated, scored or ranked, and a value the maker does not state is left out.

## Full spec sheet

24 values from 3 documents, checked against maker sources on 2026-12-14.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Manufacturer | WIRobotics |  | [venturesquare.net](https://www.venturesquare.net/1136931/) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Height (upright) | 1,800 mm | approx. ('약 180cm') | [venturesquare.net](https://www.venturesquare.net/1136931/) |
| Weight | 120 kg | approx. ('약 120kg') | [venturesquare.net](https://www.venturesquare.net/1136931/) |
| Working height range | floor level to 2+ m | lower-body height adjustment; reach to objects above 2 m | [venturesquare.net](https://www.venturesquare.net/1136931/) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Drive | 4WD / 4WS (each of four wheels driven and steered) |  | [venturesquare.net](https://www.venturesquare.net/1136931/) |
| Wheel count | 4 |  | [venturesquare.net](https://www.venturesquare.net/1136931/) |
| Top speed | 1.5 m/s |  | [venturesquare.net](https://www.venturesquare.net/1136931/) |
| Motion modes | forward/backward, lateral, in-place rotation (omnidirectional) |  | [venturesquare.net](https://www.venturesquare.net/1136931/) |

### Terrain & Navigation Limits

| Spec | Value | Note | Source |
|---|---|---|---|
| Maximum slope | 7 ° | press release; bogie suspension keeps wheel contact on uneven floors | [venturesquare.net](https://www.venturesquare.net/1136931/) |
| Step | 20 mm | press release | [venturesquare.net](https://www.venturesquare.net/1136931/) |

### Power & Battery

| Spec | Value | Note | Source |
|---|---|---|---|
| Hot-swap battery | planned for the production version | not on the CES prototype | [venturesquare.net](https://www.venturesquare.net/1136931/) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| Head cameras | stereo-vision RGB-D camera + ToF depth camera |  | [venturesquare.net](https://www.venturesquare.net/1136931/) |
| 2D LiDAR count | 3 | mobile base | [venturesquare.net](https://www.venturesquare.net/1136931/) |
| IMU | 6-axis | mobile base | [venturesquare.net](https://www.venturesquare.net/1136931/) |

### Manipulation

| Spec | Value | Note | Source |
|---|---|---|---|
| Arm payload | 3 kg | per press release; low-friction, low-inertia arm drive | [venturesquare.net](https://www.venturesquare.net/1136931/) |
| Hook-grip load | 30+ kg | fingers bent into a hook | [venturesquare.net](https://www.venturesquare.net/1136931/) |
| Fingertip force (max) | 40 N |  | [venturesquare.net](https://www.venturesquare.net/1136931/) |
| Fingertip force sensing resolution | ~50 gf | without separate tactile sensors | [venturesquare.net](https://www.venturesquare.net/1136931/) |

### Actuation & Joints

| Spec | Value | Note | Source |
|---|---|---|---|
| Degrees of freedom | 52 | arms 7 x 2, hands 15 x 2, neck/waist/lower body 5, mobile base 3 (kinematic) | [venturesquare.net](https://www.venturesquare.net/1136931/) |
| Hand DoF | 15 | per hand | [venturesquare.net](https://www.venturesquare.net/1136931/) |
| DoF per arm | 7 |  | [venturesquare.net](https://www.venturesquare.net/1136931/) |
| Backdrivability | whole-body backdrivable with proprioceptive force sensing |  | [venturesquare.net](https://www.venturesquare.net/1136931/) |

### Safety & Compliance

| Spec | Value | Note | Source |
|---|---|---|---|
| Behaviour on power loss | mechanical gravity compensation in neck, waist and lower body holds posture without power |  | [venturesquare.net](https://www.venturesquare.net/1136931/) |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Availability | Orders in Korea from 2027; US research upper-body platform first; production ALLEX-02 and bipedal ALLEX research platform in 2028 |  | [venturesquare.net](https://www.venturesquare.net/1136931/) |

## Documents

- [VentureSquare: ALLEX-02 press release coverage (14 Dec 2026)](https://www.venturesquare.net/1136931/)
- [ZDNet Korea (14 Dec 2026)](https://zdnet.co.kr/view/?no=20261214101904)
- [Seoul Economic Daily (14 Dec 2026)](https://en.sedaily.com/business/2026/12/14/wirobotics-unveils-wheeled-humanoid-robot)

## Notes

First shown 14 Dec 2026 for CES 2027 (6-9 Jan, LVCC South Hall 3, booth 40708). Figures come from WIRobotics' press release as reported by Korean press; no ALLEX-02 page on corp.wirobotics.com yet. Orders in Korea from 2027, upper-body research platform to the US first, mass-production version 2028. Arm payload 3 kg each; 7 deg slope and 20 mm step per press release (not yet on a maker page, so not in terrain fields).

## Sources

- Official page: [corp.wirobotics.com](https://corp.wirobotics.com/en/product/allex)
- [venturesquare.net](https://www.venturesquare.net/1136931/)
- [zdnet.co.kr](https://zdnet.co.kr/view/?no=20261214101904)
- [en.sedaily.com](https://en.sedaily.com/business/2026/12/14/wirobotics-unveils-wheeled-humanoid-robot)
- [corp.wirobotics.com](https://corp.wirobotics.com/ko)
- [corp.wirobotics.com](https://corp.wirobotics.com/en)
- [corp.wirobotics.com](https://corp.wirobotics.com/ko/contact-us)

---

*Robot Catalog — generated from data/robots.json (last merged 2026-12-22). Source repository: https://github.com/htcrefactor/robot-catalog*
