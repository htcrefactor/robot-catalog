#!/usr/bin/env python3
"""Media sweep 2026-12-01: add Vstone AirZero, Suzuki MITRA, LG CLOiD (bipedal) and XNOVA Robo Buddy Crew,
and refresh the OMRON LD-150/LD-300 records with the 2026-11-30 order-start release."""
import json, os

ROOT = os.path.dirname(os.path.abspath(__file__)) if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')) else '/workspace/rc-sweep-1201'

def load(name):
    p = os.path.join(ROOT, 'data/parts', name)
    return json.load(open(p, encoding='utf-8')), p

def save(recs, p):
    with open(p, 'w', encoding='utf-8') as f:
        json.dump(recs, f, ensure_ascii=False, indent=1)
        f.write('\n')

AIRZERO = {
 "id": "vstone-airzero",
 "name": "AirZero",
 "manufacturer": "Vstone",
 "country": "Japan",
 "category": "Humanoid",
 "locomotion": "Wheeled",
 "release_year": 2026,
 "status": "Commercial",
 "length_mm": 616,
 "width_mm": 530,
 "height_mm": 1522,
 "weight_kg": 97,
 "payload_kg": None,
 "max_speed_mps": None,
 "min_speed_mps": None,
 "wheel_diameter_mm": 203,
 "wheel_count": 4,
 "dof": None,
 "runtime_h": None,
 "battery_wh": 1440,
 "ip_rating": None,
 "api_support": None,
 "sdk_available": None,
 "sdk_name": None,
 "onboard_compute": True,
 "compute_detail": "YUAN Pandora or ARC6N0 NX, both with an NVIDIA Jetson Orin NX 16GB; the mobile build adds a separate ROS PC for the cart",
 "ros_support": True,
 "sensors": [
  "Intel RealSense D435i RGB-D camera",
  "Livox Mid-360 3D LiDAR (two in the mobile example build)",
  "RGB camera in each gripper",
  "Microphone and speaker"
 ],
 "price_observations": [
  {"date": "2026-11-30", "amount": 7150000, "currency": "JPY", "kind": "list",
   "source": "https://prtimes.jp/main/html/rd/p/000000116.000038478.html",
   "note": "Mobile build: 4WDS cart with lift, cart ROS PC, Jetson Orin NX 16GB PC, 2x Livox Mid-360, RealSense D435i, 2 RGB cameras; tax included, made to order"},
  {"date": "2026-11-30", "amount": 3850000, "currency": "JPY", "kind": "list",
   "source": "https://prtimes.jp/main/html/rd/p/000000116.000038478.html",
   "note": "Fixed-stand build without the cart; tax included. Orders for this build placed by 2027-01-31 are offered at JPY 2,750,000 (launch sale)"}
 ],
 "official_url": "https://www.vstone.co.jp/products/vs_mpr_01/index.html",
 "sources": [
  "https://www.vstone.co.jp/products/vs_mpr_01/index.html",
  "https://prtimes.jp/main/html/rd/p/000000116.000038478.html"
 ],
 "summary": "Vstone's cart-type dual-arm robot: a humanoid upper body with two 7-motor arms and a lift column on a four-wheel independently steered base, sold for physical-AI work from floor level up to cupboard height.",
 "verification": "official",
 "note": "Sales started 2026-11-30 (model VS-MPR-01; development was announced in July 2026). Maker example build: 530 x 616 x 1,522 mm with the lift at its top, about 97 kg, LiFe battery 24 V / 1,440 Wh or AC 100 V, 28 motors (wheels 8, arms 7x2, lift 1, head 3, grippers 1x2). Vstone states a motor count, not a DoF count, so dof stays empty, as do payload, speed and runtime, which the maker does not publish. All four wheels steer independently and have independent suspension (203 mm wheels), so the robot can move sideways without turning. Indoor use only. ROS 2, MuJoCo and NVIDIA Isaac Sim are supported and a 3D model of the body ships with the robot for sim-to-real work. Grippers follow the open-source YUBI design and can be swapped for other end effectors; a face module and a fixed mounting stay are order options. Shown at RoboNext 2026 in Osaka, 2-4 December 2026."
}

MITRA = {
 "id": "suzuki-mitra",
 "name": "MITRA",
 "manufacturer": "Suzuki",
 "country": "Japan",
 "category": "Mobile platform",
 "locomotion": "Wheeled",
 "release_year": 2026,
 "status": "Announced",
 "length_mm": None,
 "width_mm": None,
 "height_mm": None,
 "weight_kg": None,
 "payload_kg": 100,
 "max_speed_mps": 1.67,
 "min_speed_mps": None,
 "wheel_diameter_mm": None,
 "wheel_count": 4,
 "dof": None,
 "runtime_h": None,
 "battery_wh": None,
 "ip_rating": None,
 "api_support": True,
 "sdk_available": None,
 "sdk_name": None,
 "onboard_compute": None,
 "compute_detail": None,
 "ros_support": None,
 "sensors": [],
 "price_usd": None,
 "price_note": None,
 "official_url": "https://www.suzuki.co.jp/release/d/2026/1130/",
 "sources": [
  "https://www.suzuki.co.jp/release/d/2026/1130/",
  "https://www.suzuki.co.jp/release/d/2026/1130/pdf/1130.pdf",
  "https://pr.mono.ipros.com/suzuki/product/detail/2001558926/",
  "https://pr.mono.ipros.com/suzuki/product/detail/2001624018/"
 ],
 "summary": "Suzuki's multi-purpose electric cart, sold as a 'robot's foot': a four-wheel platform rated for a 100 kg load and 6 km/h, which partners fit with their own autonomy, sensors and top modules.",
 "verification": "official",
 "note": "Suzuki announced the MITRA business on 2026-11-30 and starts shipments in February 2027; the price is not disclosed (sale or lease). Maker figures: top speed 6 km/h (1.67 m/s, converted), 100 kg load with an 8 degree grade, and about 10 degrees without load in the release; the rear pair is driven by independent motors, the front wheels use power steering, all four have suspension, and the body is waterproof, rustproof and dustproof. Dimensions, weight, battery capacity and runtime are not published. It is a base rather than a complete robot: partners add autonomy, AI, sensing and top modules, which is why it is filed as a mobile platform. CAN, PWM and analog interfaces are standard, remote control by RC transmitter is the default, and Suzuki's own product pages state the robot is for pre-sale prototype use. A linear-maglev facility inspection robot for JR Central (Minervalpha) is built on it. An India venture through Suzuki's SMILE lab is planned."
}

CLOID_BIPEDAL = {
 "id": "lg-cloid-bipedal",
 "name": "CLOiD (bipedal)",
 "manufacturer": "LG Electronics",
 "country": "South Korea",
 "category": "Humanoid",
 "locomotion": "Legged",
 "release_year": None,
 "status": "Announced",
 "length_mm": None,
 "width_mm": None,
 "height_mm": None,
 "weight_kg": None,
 "payload_kg": None,
 "max_speed_mps": None,
 "min_speed_mps": None,
 "wheel_diameter_mm": None,
 "wheel_count": None,
 "dof": None,
 "runtime_h": None,
 "battery_wh": None,
 "ip_rating": None,
 "api_support": None,
 "sdk_available": None,
 "sdk_name": None,
 "onboard_compute": None,
 "compute_detail": None,
 "ros_support": None,
 "sensors": [],
 "price_usd": None,
 "price_note": None,
 "official_url": "https://www.lg.com/global/newsroom/news/corporate/lg-electronics-to-showcase-lifes-good-where-physical-ai-moves-life-forward-at-ces-2027/",
 "sources": [
  "https://www.lg.com/global/newsroom/news/corporate/lg-electronics-to-showcase-lifes-good-where-physical-ai-moves-life-forward-at-ces-2027/"
 ],
 "summary": "Bipedal form of LG's CLOiD humanoid, shown for the first time in the CES 2027 invitation to walk into a living space; LG reveals it at LG World Premiere on 5 January 2027.",
 "verification": "official",
 "note": "LG newsroom (2026-12-01): the CES 2027 invitation pictures LG CLOiD standing on two legs, which LG says is the humanoid's first appearance in a bipedal form, and LG will reveal it at the LG World Premiere press conference on 2027-01-05 and show it at its CES 2027 booth from 6 to 9 January. LG publishes no height, weight, DoF, speed, payload, runtime or price for the bipedal form, so every spec field stays empty. The wheeled home robot LG showed at CES 2026 is the separate record lg-cloid.",
 "manufacturer_ko": "LG전자",
 "name_ko": "LG 클로이드 (이족보행)",
 "kr_note": "LG전자가 CES 2027 초청장에서 이족보행형 클로이드를 처음 공개했습니다. 2027년 1월 5일 LG 월드 프리미어에서 정식 공개 예정이며, 국내 출시 시기와 가격은 아직 발표되지 않았습니다."
}

ROBO_BUDDY = {
 "id": "xnova-robo-buddy-crew",
 "name": "Robo Buddy Crew",
 "manufacturer": "XNOVA",
 "country": "Japan",
 "category": "Quadruped",
 "locomotion": "Legged",
 "release_year": 2026,
 "status": "Pilot",
 "length_mm": None,
 "width_mm": None,
 "height_mm": None,
 "weight_kg": None,
 "payload_kg": None,
 "max_speed_mps": None,
 "min_speed_mps": None,
 "wheel_diameter_mm": None,
 "wheel_count": None,
 "dof": None,
 "runtime_h": 4,
 "battery_wh": None,
 "ip_rating": None,
 "api_support": None,
 "sdk_available": None,
 "sdk_name": None,
 "onboard_compute": None,
 "compute_detail": None,
 "ros_support": None,
 "sensors": [
  "360-degree camera on the back",
  "LiDAR",
  "Inertial sensor"
 ],
 "price_usd": None,
 "price_note": None,
 "official_url": "https://prtimes.jp/main/html/rd/p/000000009.000086773.html",
 "sources": [
  "https://prtimes.jp/main/html/rd/p/000000009.000086773.html",
  "https://www.shimz.co.jp/company/about/news-release/2026/2026050.html"
 ],
 "summary": "Four-legged autonomous patrol robot for construction sites, built by XNOVA with Shimizu Construction to walk a route from drawings and report worker counts, progress and material positions from its 360-degree camera.",
 "verification": "official",
 "note": "XNOVA developed the robot together with Shimizu Construction, which announced it on 2026-12-01 and will deploy it at its own sites within 2026; XNOVA offers the patrol-robot base it is built on, 'Gemba-ken' (site dog), to other industries from April 2027 at about JPY 300,000 per unit per month. The quadruped body is a commercial platform that neither company names, so the maker specs of the body (height, weight, payload, speed, battery) are not published and stay empty; the four hours of runtime per charge is Shimizu's figure for the complete robot. It generates a route from site drawings or BIM, walks it while avoiding obstacles, keeps its position with LiDAR and inertial sensing without an internet connection, and can also run night security patrols looking for intruders."
}

# ---------------------------------------------------------------- apply
recs, p = load('humanoid.json')
have = {r['id'] for r in recs}
assert 'vstone-airzero' not in have and 'lg-cloid-bipedal' not in have
recs.append(AIRZERO)
recs.append(CLOID_BIPEDAL)
for r in recs:
    if r['id'] == 'lg-cloid':
        r['sources'] = list(dict.fromkeys(r['sources'] + [
            "https://www.lg.com/global/newsroom/news/corporate/lg-electronics-to-showcase-lifes-good-where-physical-ai-moves-life-forward-at-ces-2027/"]))
        r['note'] = (r['note'].rstrip() + " | LG newsroom (2026-12-01): LG says it will show CLOiD in a bipedal form for the first "
                     "time at LG World Premiere on 2027-01-05 (CES 2027). That form is recorded separately as lg-cloid-bipedal; "
                     "this record stays the wheeled CES 2026 home robot.")
save(recs, p)

recs, p = load('platform.json')
assert 'suzuki-mitra' not in {r['id'] for r in recs}
recs.append(MITRA)
save(recs, p)

recs, p = load('quadruped.json')
assert 'xnova-robo-buddy-crew' not in {r['id'] for r in recs}
recs.append(ROBO_BUDDY)
save(recs, p)

# ---------------------------------------------------------------- OMRON refresh
EU = "https://industrial.omron.eu/en/news-discover/news/new-ld-series-autonomous-mobile-robots"
ADD = (" | OMRON Europe release (2026-11-30): orders are open in the Americas and Europe, other regions follow, shipments "
       "begin January 2027. Adds wireless inductive charging in 18 minutes, charge-to-runtime 1:17 (LD-150) and 1:16 "
       "(LD-300), ramps up to 5 degrees, ESD protection as standard, ISO Class 5 cleanroom compatibility, and 2.5x the "
       "payload of the previous LD generation in the same or a smaller footprint; FLOW Core manages mixed fleets up to "
       "100 AMRs.")
recs, p = load('amr-agv.json')
seen = set()
for r in recs:
    if r['id'] in ('omron-ld-150', 'omron-ld-300'):
        if EU not in r['sources']:
            r['sources'].append(EU)
        if 'OMRON Europe release (2026-11-30)' not in r['note']:
            r['note'] = r['note'].rstrip() + ADD
        seen.add(r['id'])
assert seen == {'omron-ld-150', 'omron-ld-300'}, seen
save(recs, p)
print("applied")
