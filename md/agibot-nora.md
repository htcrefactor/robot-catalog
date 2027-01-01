# AgiBot (Zhiyuan Robotics) NORA

> Concept-stage hyper-humanoid 'embodied idol' for entertainment and retail: 174 cm, 49 kg, up to 103 DoF with 21-DoF hands, commercial version planned for 2027.

- Catalog page: https://htcrefactor.github.io/robot-catalog/robot.html?id=agibot-nora
- Structured data (schema.org Product, JSON-LD): https://htcrefactor.github.io/robot-catalog/jsonld/agibot-nora.json
- Category: Humanoid
- Manufacturer: AgiBot (Zhiyuan Robotics) (China)
- Verification: official — checked against a maker source

## Core specs

| Field | Value |
|---|---|
| Height | 1,740 mm |
| Weight | 49 kg |
| Degrees of freedom | 103 |
| Released | 2026 |
| Status | In development |
| Sensors | LiDAR, 6-camera 720° vision, 20-microphone array |

Fields the maker does not publish are left out here — the catalog never fills a value by guess. Prices are list or starting prices where the maker states one.

## Full spec sheet

22 values from 3 documents, checked against maker sources on 2026-12-30.

### Identity

| Spec | Value | Note | Source |
|---|---|---|---|
| Unveiled | 2026-12-29 | Concept model; commercial version expected 2027 | [agibot.com](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx) |

### Dimensions & Mass

| Spec | Value | Note | Source |
|---|---|---|---|
| Height (standing) | 174 cm |  | [agibot.com](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx) |
| Weight | 49 kg |  | [agibot.com](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx) |
| Material | Titanium-magnesium alloy skeleton, 3D microlattice artificial muscles, flexible textile outer skin | BioForm architecture | [agibot.com](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx) |

### Mobility & Performance

| Spec | Value | Note | Source |
|---|---|---|---|
| Total degrees of freedom | 103 | 'Up to 103' with the 21-DoF dexterous hands fitted | [agibot.com](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx) |

### Charging & Docking

| Spec | Value | Note | Source |
|---|---|---|---|
| Charging method | Autonomous recharging across venues |  | [agibot.com](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx) |

### Sensors & Perception

| Spec | Value | Note | Source |
|---|---|---|---|
| Microphone | 20-microphone, 720° audio array | 99.33% Chinese wake-word recognition, 97.31% sound-source direction accuracy | [agibot.com](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx) |
| LiDAR | LiDAR | Model not stated | [agibot.com](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx) |
| Cameras | 6 (720° vision system) |  | [agibot.com](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx) |
| Obstacle detection range | 15 m | Detects obstacles up to 15 m away | [agibot.com](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx) |
| Minimum detectable obstacle height | 5 mm | Obstacles as low as 5 mm off the ground | [agibot.com](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx) |

### Compute & Software

| Spec | Value | Note | Source |
|---|---|---|---|
| AI | WITA-Omni multimodal interaction model; AGILE whole-body motion control model; GO-3 Preview (hands) |  | [agibot.com](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx) |

### Manipulation

| Spec | Value | Note | Source |
|---|---|---|---|
| Hand DoF | 21 | Optional direct-drive dexterous hands; more than 40 gestures | [agibot.com](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx) |

### Actuation & Joints

| Spec | Value | Note | Source |
|---|---|---|---|
| Head DoF | 29 | With more than 40 groups of artificial facial muscles | [gasgoo.com](https://www.gasgoo.com/apps/e060bad9eca91db7f01403fc7120041f/robot/news/70482390-%E6%99%BA%E5%85%83%E5%8F%91%E5%B8%83%E8%B6%85%E6%8B%9F%E4%BA%BA%E6%9C%BA%E5%99%A8%E4%BA%BAnora) |
| Waist DoF | 5 | Dual-rotation parallel 'ballet waist' | [cnstock.com](https://www.cnstock.com/commonDetail/849016) |
| DoF per leg | 6 |  | [cnstock.com](https://www.cnstock.com/commonDetail/849016) |
| Joint motor | SlimJoint actuators with integrated titanium-alloy transmission; MyoDrive linear actuators |  | [agibot.com](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx) |
| Peak linear actuator thrust | 8,000 N | MyoDrive; about 16 times body weight | [agibot.com](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx) |
| Linear actuator speed | 550 mm/s | MyoDrive, up to | [gasgoo.com](https://www.gasgoo.com/apps/e060bad9eca91db7f01403fc7120041f/robot/news/70482390-%E6%99%BA%E5%85%83%E5%8F%91%E5%B8%83%E8%B6%85%E6%8B%9F%E4%BA%BA%E6%9C%BA%E5%99%A8%E4%BA%BAnora) |
| Peak torque | 450 N·m | 'Greater than 450 N·m' (MyoDrive peak torque, Chinese launch coverage) | [gasgoo.com](https://www.gasgoo.com/apps/e060bad9eca91db7f01403fc7120041f/robot/news/70482390-%E6%99%BA%E5%85%83%E5%8F%91%E5%B8%83%E8%B6%85%E6%8B%9F%E4%BA%BA%E6%9C%BA%E5%99%A8%E4%BA%BAnora) |

### Audio, Lights & HMI

| Spec | Value | Note | Source |
|---|---|---|---|
| Facial micro-expressions | 30 | More than 30; facial response under 200 ms, eye-tracking error 3° or less | [agibot.com](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx) |

### Commercial

| Spec | Value | Note | Source |
|---|---|---|---|
| Sales status | Concept; commercial version planned for 2027; brand partnership inquiries open | No price announced | [agibot.com](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx) |

## Documents

- [AGIBOT press release: AGIBOT Unveils NORA](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx)
- [Gasgoo launch report](https://www.gasgoo.com/apps/e060bad9eca91db7f01403fc7120041f/robot/news/70482390-%E6%99%BA%E5%85%83%E5%8F%91%E5%B8%83%E8%B6%85%E6%8B%9F%E4%BA%BA%E6%9C%BA%E5%99%A8%E4%BA%BAnora)
- [China Securities Journal launch report](https://www.cnstock.com/commonDetail/849016)

## Notes

Unveiled 2026-12-29 (concept model; commercial version expected 2027; no price, battery life or customers announced). 103 DoF includes the optional 21-DoF hands (29 head, 5 waist, 6 per leg). Maker's English press release gives height, weight, DoF and sensing; actuator figures (8000 N, 550 mm/s) are in the same release, torque/response figures from Chinese coverage of the launch. Locomotion not stated on the release, so left empty.

## Sources

- Official page: [agibot.com](https://www.agibot.com/news/newsroom/agibot-unveils-nora-an-advanced-ai-powered-hyper-vb4epx)
- [gasgoo.com](https://www.gasgoo.com/apps/e060bad9eca91db7f01403fc7120041f/robot/news/70482390-%E6%99%BA%E5%85%83%E5%8F%91%E5%B8%83%E8%B6%85%E6%8B%9F%E4%BA%BA%E6%9C%BA%E5%99%A8%E4%BA%BAnora)
- [cnstock.com](https://www.cnstock.com/commonDetail/849016)
- [technode.com](https://technode.com/2026/12/29/agibot-debuts-nora-humanoid-robot-with-human-like-looks-dance-skills-and-outfit-changing-capabilities/)

---

*Robot Catalog — generated from data/robots.json (last merged 2027-01-02). Source repository: https://github.com/htcrefactor/robot-catalog*
