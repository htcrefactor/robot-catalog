# Robot record schema (one JSON object per robot; file = JSON array)
{
  "id": "unitree-go2-pro",            // lowercase slug manufacturer-model
  "name": "Go2 Pro",
  "manufacturer": "Unitree Robotics",
  "country": "China",                  // manufacturer HQ country
  "category": "Quadruped",             // one of: AMR, AGV, Humanoid, Quadruped, Wheel-legged, Indoor delivery, Outdoor delivery, Mobile platform
  "locomotion": "Legged",              // one of: Wheeled, Tracked, Legged, Wheel-legged
  "release_year": 2023,
  "status": "Commercial",              // Commercial, Pre-order, Pilot, Research, Discontinued
  "length_mm": null, "width_mm": null, "height_mm": null,
  "weight_kg": null,
  "payload_kg": null,                  // rated payload
  "max_speed_mps": null,               // m/s (convert km/h ÷ 3.6)
  "min_speed_mps": null,               // only if spec states a minimum / creep speed
  "wheel_diameter_mm": null,           // drive wheel diameter (inch × 25.4); null for legged
  "wheel_count": null,
  "dof": null,                         // total actuated DoF (legged/humanoid)
  "runtime_h": null,                   // typical runtime per charge, hours
  "battery_wh": null,
  "ip_rating": null,                   // e.g. "IP54" exactly as stated; null if not stated
  "safety_standards": [],              // standards the maker states the robot is designed/certified to, in the maker's wording: "ISO 3691-4", "EN ISO 13849-1", "ANSI/ITSDF B56.5"
  "certifications": [],               // marks/certificates the maker states: "CE", "UL 3100", "FCC Part 15 Subpart B", "KC", "KIRIA outdoor mobile robot operation safety certification"
  "safety_pl": null,                  // stated performance level / safety integrity, e.g. "PL d", "SIL 2"; null if not stated
  "safety_note": null,                // qualifier on the two lists: exclusions ("ISO 3691-4 except Clause 4.4…"), scope ("for the IoT devices"), an explicit absence of certification, or a conflict between two maker documents
  "safety_source": null,              // maker URL that states these values; must also be listed in `sources`
  "api_support": null,                 // true/false/null: documented programmatic API (REST/gRPC/ROS/etc.) for customers
  "sdk_available": null,               // true/false/null: official SDK published/offered
  "sdk_name": null,
  "sdk": {                             // structured SDK facts (null when no official SDK is published)
    "languages": ["C++", "Python"],    // languages the maker's SDK is published in
    "open_source": true,               // true/false/null: SDK source published under an open-source licence
    "license": "BSD-3-Clause",         // SPDX id, or the licence's own name for a non-OSI licence
    "url": "https://github.com/…"      // maker's SDK repository or download page
  },
  "onboard_compute": null,             // true/false/null: user-accessible onboard compute
  "compute_detail": null,              // e.g. "NVIDIA Jetson Orin NX 16GB"
  "compute_soc": null,                 // chip/SoC as the maker states it, e.g. "NVIDIA Jetson AGX Orin 32GB"
  "compute_tops": null,                // AI performance in TOPS as the maker states it (number); null when not stated
  "compute_tops_precision": null,      // precision the maker states with that figure (e.g. "INT8", "FP4"); omitted when none
  "compute_memory_gb": null,           // memory of that onboard computer, GB
  "compute_source": null,              // URL of the maker page/datasheet that states these compute values
  "ros_support": null,                 // true/false/null: ROS (any distribution) support from the maker
  "ros2_support": null,                // true/false/null: official ROS 2 packages from the maker
  "ros2_url": null,                    // maker's ROS 2 packages or documentation
  "sim_models": {                      // official simulation models; omit the keys a robot has none of
    "urdf":   {"url": "https://github.com/…/Lite3.urdf", "license": "BSD-3-Clause"},
    "mjcf":   {"url": "…", "license": "…"},   // MuJoCo XML model
    "usd":    {"url": "…", "license": "…"},   // USD asset (Isaac Sim, Omniverse)
    "isaac":  {"url": "…", "license": "…"},   // official Isaac Sim / Isaac Lab integration
    "mujoco": {"url": "…", "license": "…"},   // official MuJoCo stack when no standalone MJCF file is linked
    "gazebo": {"url": "…", "license": "…"}    // official Gazebo / Ignition packages
  },
  "open_source_repos": [               // repositories the maker publishes, with licences
    {"name": "unitree_sdk2", "url": "https://github.com/unitreerobotics/unitree_sdk2", "license": "BSD-3-Clause"}
  ],
  "sensors": [],                       // short strings, e.g. "3D LiDAR", "Depth camera"
  "price_observations": [],           // dated prices from the maker or its own store (see below)
  "price_usd": null,                  // legacy single price; null on a record that has price_observations
  "price_note": null,                  // free-text price note; only kept where the legacy price is still the only one
  "official_url": null,
  "sources": [],                       // URLs actually opened that support the numbers
  "last_verified": null,               // ISO date (YYYY-MM-DD) the record was last checked against a maker source; absent until a check happens
  "kr_distributors": [],               // Korean sales channels: [{name, kind, url}], kind = "direct" (maker's own Korean sales), "distributor" (official Korean distributor), "reseller"; url = the page that shows the channel
  "kr_note": null,                     // one short Korean-market note (sales model, availability, Korean naming)
  "name_ko": null,                     // official Korean product name from the maker's Korean page; null when the maker has none
  "manufacturer_ko": null,             // Korean name of the maker, as the maker writes it
  "summary": ""                        // one plain sentence, what it is for
}
Rules: never guess; unknown = null. Prefer manufacturer spec pages/datasheets. Numbers as numbers.

## Terrain and mobility (`max_slope_deg`, `max_step_height_mm`, `stairs`, …)

The catalog keeps six optional terrain values plus the stairs flag (Issue #166). Every key carries its
unit, and every value is what the maker states — never a test result, a competitor figure or a guess
from a photo or from another field.

```json
"max_slope_deg": 30,            // steepest grade the maker says it drives/climbs, degrees
"max_step_height_mm": 220,      // tallest single step or obstacle the robot crosses, mm
"stairs": "yes",                // "yes", "no" or "unspecified", in the maker's own statement; absent when the maker says nothing
"stairs_max_riser_mm": 180,     // tallest stair riser it climbs; only with stairs "yes"
"min_turning_radius_mm": 0,     // 0 when the maker states it turns in place
"ground_clearance_mm": 25,
"min_door_width_mm": 800        // narrowest doorway the maker says it passes
"terrain_source": "https://…"   // maker URL that states these values; always also in `sources`
```

- **Official maker sources only**: the maker's page, datasheet, brochure, manual or press release.
  A distributor page, a store listing, a competitor catalogue or a news article is never used, and a
  field with no maker value stays absent (not `null`, not zero).
- **Sane ranges** (`scripts/validate.py` fails outside them): `max_slope_deg` 0–60, `max_step_height_mm`
  0–1200, `stairs_max_riser_mm` 0–600, `min_turning_radius_mm` 0–10000, `ground_clearance_mm` 0–600,
  `min_door_width_mm` 300–5000.
- **`stairs`** is a statement, not a deduction. `yes` only when the maker says it climbs stairs (a stair
  step height, a stair slope or the words itself); `no` only when the maker says it cannot. A published
  step height on a wheeled robot does not make `stairs` "no"; leave it absent.
- **Ranges**: when the maker states a range ("20–25 cm stairs", "100–200 mm obstacles", "clearance
  25–28 mm"), the value is the lower bound — the figure a buyer can count on — and the full range is
  written in the record's `note`/`notes`.
- **Two maker documents that disagree**: keep the more conservative value (or the one the robot's own
  page states where the other is a general brochure) and record the other in `note`/`notes`, as AGENTS.md
  requires for any conflict.
- **Percent grade to degrees**: some makers publish a grade in percent. It is converted with
  `degrees = atan(percent / 100)` and the original figure is kept in the note (for example "±5% at
  0.5 m/s (2.86°)"). No conversion is stored for anything else.
- **`terrain_source`** is the single maker URL that states the terrain values, and it is always listed in
  the record's `sources`. It is omitted when the values come from more than one maker document (for
  example a product page and a user manual); the record's `sources` then hold them all.
- **`stairs_max_riser_mm` requires `stairs: "yes"`** — a riser height with stairs "no" or absent is a
  contradiction and fails validation.
- These fields are filters, never a score or a ranking, and an empty value is never filled in by the site.

## Dated price observations (`price_observations`)
A price is a dated observation, not a standing fact: maker prices change, and a number without the
day it was checked cannot be compared with another. Each entry is

```json
{"date": "2026-11-17", "amount": 2800, "currency": "USD", "kind": "list",
 "source": "https://shop.unitree.com/products/unitree-go2",
 "note": "Go2 Pro without controller; US$3,050 with controller"}
```

- `date` — the day the price was checked on that page, `YYYY-MM-DD`. Never a date the page itself does not state.
- `amount` — the number as the page states it, in `currency`. No conversion is stored.
- `currency` — ISO 4217 code. It must have a rate in `data/fx.json` so the site can show KRW.
- `kind` — one of `list` (the price of the model or variant), `from` (a "starting at" price), `rental`
  (a hire or subscription rate), `edu` (an education-edition price).
- `source` — the maker page or the maker's own store page that states the price; it is always also in
  the record's `sources`. Never a competitor, reseller or aggregator.
- `note` — optional, omitted when empty: which variant the figure is for, what it excludes, or what
  the rental rate covers.

A variant worth its own price point gets its own observation on the same date (for example
`faraday-future-fx-aegis` carries the Aegis, Classic Pro, Classic Edu and Classic Ultra prices), so
nothing is collapsed into a range and no average is invented.

**KRW is never stored.** `data/fx.json` (`scripts/build_fx.py`) holds KRW cross rates with the ECB
reference date, and the page converts at display time, printing the rate and its date next to the
figure. That keeps the rate auditable and lets an old observation be read at today's rate.

## Legacy prices
`price_usd` / `price_note` are the single-price form this schema had before dated observations.
Records migrated to `price_observations` carry `price_usd: null` and `price_note: null`, and their
statement is kept in the observation's `note`. The field stays because a record whose price cannot
be re-established from a maker page on a known date (typically the HumanoidStore-sourced humanoids)
would otherwise lose its price: those records keep the number they have and the site shows it as a
recorded, undated price without converting it. A record must not carry both a dated observation and
the legacy figure — `scripts/validate.py` fails on that.

Developer-readiness fields (`sdk`, `ros2_support`/`ros2_url`, `sim_models`, `open_source_repos`):
- Only the maker's own repository or documentation counts. A community port, a distributor mirror or a
  third-party converter is never listed; leave the field null instead.
- `sdk_available`, `sdk_name` and `ros_support` stay the headline yes/no; `sdk` adds languages, licence
  and link. When a field is filled, its URL goes into that record's `sources`.
- `license` is the licence as the repository states it (SPDX id where one exists, otherwise its name,
  e.g. "Boston Dynamics SDK License"). `open_source` is true only for an OSI/FSF-style open licence;
  source-available SDKs such as Spot's are false.
- `sim_models` keys: `urdf`, `mjcf` (MuJoCo XML), `usd`, `isaac`, `mujoco`, `gazebo`. Add only the ones
  the maker actually publishes, each with the link and the licence of that model. No scoring or ranking.

## Software ecosystem (`ros_distros`, `api_access`, issue #186)

A developer's first questions are whether the robot runs ROS 2, in which languages the SDK is
published, whether an official simulation model exists, and how the SDK is obtained. The catalog
already carried the yes/no and the assets (`ros_support`, `ros2_support`/`ros2_url`, `sdk`,
`sim_models`); this issue adds the two values those fields cannot state.

```json
"ros_distros": ["humble", "jazzy"],  // ROS distributions the maker names, lowercase, sorted
"ros_source": "https://github.com/unitreerobotics/unitree_ros2",  // maker URL that states them
"api_access": "open",                // open | gated | none
"api_source": "https://github.com/unitreerobotics/unitree_sdk2"  // maker URL that states how
```

- **`ros_distros`** — the ROS distributions the maker's own page, manual, repository or datasheet
  names, in their own wording and lowercase (`kinetic`, `melodic`, `noetic`, `foxy`, `galactic`,
  `humble`, `iron`, `jazzy`, `kilted`, `rolling`). Only with `ros_support: true`; absent when the
  maker states ROS but no distribution. A distribution is never inferred from a `package.xml`, a
  branch name or a binary that happens to exist: the maker has to say it.
- **`ros_source`** — the one maker URL that states the ROS support and the distributions. It is
  always also in the record's `sources`, and it is required whenever `ros_distros` is present.
- **`api_access`** — how a developer obtains the SDK or API: `open` (the maker publishes it for
  anyone to download or clone, for example a public repository or a public download page), `gated`
  (only after registration, an account, approval, a licence agreement or a quote) or `none` (the
  maker states it offers no public API or SDK). Only the maker's own page, repository or a maker
  document counts; a reseller's developer portal or a community client is never a source.
- **`api_source`** — the maker URL that shows how the SDK is obtained, always also in `sources`,
  required whenever `api_access` is present.
- `api_access` `open`/`gated` goes with `api_support: true`; `none` goes with `api_support: false`.
- Each value is filled only where the maker states it; nothing is inferred from a third-party
  repository, a distributor page or a competitor listing, and no field scores or ranks a robot.
  `scripts/validate.py` fails on an unknown distribution, an unknown access value, a `ros_distros`
  without `ros_support: true`, a source URL that is not in the record's `sources`, or an
  `api_access`/`api_support` pair that contradicts itself.

**Where it shows.** `robot.html` prints the distributions under ROS 2 and the access mode in the
"Build with it" panel; `table.html` carries `ROS distros`, `SDK languages`, `Simulation models` and
`API access` columns; `index.html` and `table.html` filter on ROS 2, a distribution, a language, a
simulation format and the access mode (the choice kept in the address); `chips.html` groups robots
by software ecosystem under the compute chips; `data/robots.csv`, `md/<id>.md`, `llms.txt` and the
JSON-LD `additionalProperty` list all carry them. Every UI string is in `assets/i18n.js` in both
languages.

Safety fields: fill only from a maker source (site, datasheet, manual) or a certification registry, never from a
competitor or store. Keep the maker's own wording; do not add a standard the maker does not name. When the maker
states a standard with exclusions or calls it a design principle rather than a certificate, say so in
`safety_note` — the arrays alone would overstate it. When the maker says it is not certified, that is a value too:
leave the arrays empty and record the statement in `safety_note`.

`payload class` is not a stored field: the site derives a payload band from `payload_kg` for the filter and the
table column, so no derived value is written into the data.

Korean-market fields: `name_ko`, `manufacturer_ko`, `kr_distributors` and `kr_note` come from the maker's own Korean page or an official Korean distributor's page, listed in that record's `sources`. Leave `name_ko` null when the maker publishes no Korean product name (a model number stays as it is). `kr_distributors` is a list and may be empty; when a record has an entry, `validate.py` checks name, http(s) url and kind.

## Structured compute (`compute_*`)
The five `compute_*` fields are the filterable form of `compute_detail` (Issue #28). `compute_detail`
stays the maker's full sentence; the structured fields hold only what that sentence — or the robot's
`data/specs/<id>.json` Compute & Software rows from the same maker source — states outright.
- `compute_soc` keeps the maker's own chip wording, trimmed to the chip(s): `"NVIDIA Jetson Orin NX
  16GB"`, `"Intel Core i7-13700H"`, `"Rockchip RK3588 + NVIDIA Jetson Xavier NX"`. The chip filter
  groups these wordings into chip families in `assets/compute.js`; the grouping is UI-side, never stored.
- `compute_tops` is a **TOPS** figure only. Figures the maker states in TFLOPS (e.g. "2070 FP4 TFLOPS"
  for Jetson Thor) are a different metric and stay in `compute_detail` and the spec rows; they are not
  converted or copied into `compute_tops`.
- `compute_tops_precision` exists so a stated precision is not lost. As of 2026-11-17 no record has one:
  no maker states a precision for the TOPS figure it publishes, and the three FP4 figures in the catalog
  are TFLOPS. Omitted rather than written as null.
- `compute_memory_gb`: memory of the onboard computer named in `compute_soc`. Where the maker gives a
  range or per-computer figures, the first stated value is kept and `compute_detail` carries the rest.
- `compute_source` is the single maker URL that states these values and is always also in `sources`.
  It is null where the values come from a record's existing maker-sourced `compute_detail` but no single
  page could be re-confirmed; the record's `sources` then still apply. Never a competitor or aggregator URL.
- Machines whose maker names no chip (e.g. "8-core high-performance CPU") keep these fields null and stay
  findable through `compute_detail`.
Records with no structured compute value do not carry the value fields; readers treat a missing key as null.

## Availability and where to buy (`availability`, issue #178)

Where a robot can be bought and supported differs by country, and the Korean market depends on local
distributors. One optional object per record; every field is optional, and a record with none of the
values omits the object rather than carrying empty lists.

```json
"availability": {
  "sold_in": ["JP", "KR"],          // ISO 3166-1 alpha-2, capitals, sorted; a country the maker names
  "ordering": "distributor-only",    // direct | distributor-only | quote-only | pre-order | research-program
  "distributors": [{"name": "Clobot", "country": "KR",          // the maker's own distributor listing
                    "url": "https://spot.clobot.co.kr/",
                    "source": "https://bostondynamics.com/partners/"}],
  "support_regions": ["KR"],         // only when the maker states support separately from sales
  "source": "https://bostondynamics.com/partners/"   // or "sources": ["https://…", "https://…"]
}
```

- A country is listed only when the maker's own page or document names it as a place a buyer can order
  from: a maker headquarters, office or subsidiary there, an official store that sells into it, or an
  authorized distributor or approved system integrator the maker lists. A country dropdown in a contact
  form, a bare "global shipping" line, or a country inferred from a prefix or a competitor page is not a
  source.
- `ordering` is filled only where the maker's own page states how orders are taken; otherwise it is
  omitted. `distributors` holds entries from the maker's own distributor or partner list, each with its
  own `source`.
- `source` (one URL) or `sources` (a list, when the values come from more than one maker page) is the
  maker page behind `sold_in`, `ordering` and `support_regions`, and every URL in it is also in the
  record's `sources`.
- No score, ranking or recommendation: the fields say where a robot can be bought, not whether it is
  worth buying. `scripts/validate.py` enforces the code set, the five ordering values, https URLs, the
  source-in-`sources` rule and that a distributor's country appears in `sold_in`.

## Fleet interoperability (`interop`, issue #187)

Buyers mixing AMRs and AGVs from several makers need to know whether a vehicle speaks a standard fleet
interface or only its own cloud, because that decides the integration cost. One optional object per
record, on AMR, AGV, Indoor delivery, Outdoor delivery and Mobile platform records; a record whose
maker states nothing omits the object entirely.

```json
"interop": {
  "fleet_protocols": ["VDA 5050 v2"],              // the standard fleet interfaces the maker names
  "integration_interfaces": ["MQTT", "WMS connector"],  // the interfaces the maker publishes
  "source": "https://www.agilox.net/en/products/", // or "sources": ["https://…", "https://…"]
  "note": "AGILOX FAQ: a VDA 5050 connector based on version 2.1 …"   // the maker's own wording
}
```

- **`fleet_protocols`** — one value per standard, from this vocabulary only: `VDA 5050 v1`,
  `VDA 5050 v2`, `VDA 5050 v3`, `VDA 5050` (the maker names the standard but no version), `MassRobotics`,
  `OPC UA`, `Open-RMF`, `vendor-only` (the maker states the robot works only with its own fleet
  software). Listed in that order. The version is recorded only when the maker gives it.
- **`integration_interfaces`** — from this vocabulary only: `REST API`, `MQTT`, `ROS 2`, `PLC I/O`,
  `WMS connector`. Listed in that order.
- **What counts as supported.** Only the maker's own documentation — the product page, datasheet,
  manual, SDK documentation or press release — or the standards body's own conformance list, and only
  where it names the standard or the interface. Marketing wording such as "open", "open platform",
  "interoperable" or "works with any WMS" is **not** a statement of VDA 5050 or of any named interface,
  and the catalog does not infer one from it. A statement about the maker's whole range is recorded on
  each model it covers with the note saying so; a version the maker does not give is not filled in; an
  adapter or connector sold separately is described in `note`. An interface that belongs to the fleet
  software rather than to the vehicle is recorded too, with the component named in `note`.
- `note` is optional and carries the maker's own wording or the scope of the claim (a version, an
  adapter, a company-wide statement). It never adds a protocol the maker does not name.
- `source` (one URL) or `sources` (a list, when the values come from more than one maker page) is the
  maker page behind the values and every URL in it is also in the record's `sources`.
- `safety_standards` is not repeated here: a standard such as ISO 3691-4 or ANSI/RIA R15.08 stays in the
  safety fields and is filled only where the maker states it (issue #30).
- No score, ranking or recommendation. `scripts/validate.py` enforces the vocabulary, the list order, the
  category restriction, the https URLs and the source-in-`sources` rule.

**Where it shows.** `robot.html` prints the block as "Fleet interoperability" with a link per protocol to
`table.html?interop=<value>`; `table.html` filters on it and shows `Fleet protocols` and
`Integration interfaces` columns; `interop.html` groups the records by protocol with the methodology
note above and the interfaces the makers state. `data/robots.csv` holds `fleet_protocols`,
`integration_interfaces` and `interop_source`; `jsonld/<id>.json` carries both lists as
`additionalProperty`; `md/<id>.md` and `llms.txt` print them. The glossary entry of every value is on
`glossary.html` and `glossary.ko.html` (`fleet_protocols`, `integration_interfaces`, and the standards
list).

## Battery and charging (`battery_capacity_wh`, `battery_chemistry`, issue #192)

Runtime alone does not tell a buyer how a robot is powered or recharged. Each record may carry these
optional, maker-sourced fields; a value the maker does not state is omitted, never filled in by guess,
and nothing here is scored or ranked.

```json
"battery_capacity_wh": 564,          // maker-stated nominal battery energy in Wh (kWh × 1000); number
"battery_chemistry": "Li-ion",       // maker-stated chemistry: Li-ion, LiFePO4, Li-ion polymer, lead acid ...
"battery_swappable": true,           // true/false: maker says the pack can be removed or swapped
"charge_time_full_min": 210,         // minutes to a full charge the maker states (hours × 60); number
"auto_dock": true,                   // true/false: maker states autonomous/automatic docking or charging
"dock_type": "charging dock",        // charging dock | battery swap station | wireless charging | cable | contact plate
"opportunity_charging": true,        // true/false: maker states charging between missions / during work
"battery_certs": ["UN 38.3", "IEC 62133"]   // battery safety/transport standards the maker names
```

- **Official maker sources only.** Every value comes from the maker's own page, datasheet, manual or
  press release, and the URL is listed in the record's `sources`. When two maker documents disagree,
  keep the official value (and the other value in `note`/`notes`). A distributor, competitor catalogue,
  reseller listing or news article is never a source.
- **`battery_capacity_wh`** is the maker-stated nominal energy in watt-hours. A figure stated in kWh
  is converted by ×1000. Ampere-hours at a voltage, a "larger than previous model" statement or a
  computed V × Ah figure is not copied here: where a derived figure is stored in the older headline
  `battery_wh`, that field stays separate and its derivation is noted. When a maker states several
  pack options, the record carries the base / headline figure the maker publishes for the model; the
  options stay in the spec sheet.
- **`battery_chemistry`** is the chemistry the maker names. Common normalised values are `Li-ion`,
  `Li-ion (ternary)`, `LiFePO4`, `Li-ion polymer` and `lead acid`; a maker's alternative or unclear
  battery description is left out rather than guessed. Cell-format marketing names (for example
  "Blade Battery") are not a chemistry and are not stored here.
- **`battery_swappable`**, **`auto_dock`** and **`opportunity_charging`** are booleans. Only the maker's
  statement fills them: `false` is recorded only where the maker explicitly says no, not where the
  field is merely unstated. Swapping by hand, quick-release packs and hot-swap all count as
  `battery_swappable: true`.
- **`charge_time_full_min`** is minutes to a full charge. Ranges use the upper bound (the longest
  stated full charge), and `≤` / `about` keep the stated bound. A 10–90 % or 20–80 % opportunity-charge
  figure is **not** a full-charge time and is left out; the start/end state of charge stays in the spec
  sheet. One charger or the base charger is used when the maker distinguishes options; charger-specific
  figures remain in the spec sheet.
- **`dock_type`** is one of `charging dock` (a station, stand or pile the robot docks onto),
  `battery swap station`, `wireless charging`, `cable` (a manual cable or plug-in charger) or
  `contact plate` (floor charging contacts). It describes the charging hardware the maker states, not
  a navigation marker or a docking precision figure.
- **`battery_certs`** is the list of battery safety and transport standards the maker names, normalised
  to `UN 38.3`, `IEC 62133`, `IEC 62619`, `UL 2271`, `UL 2054` and `GB 31241-2014`, in that order.
  A generic product certification (CE, FCC) is not a battery certification and stays in `certifications`.
- `scripts/validate.py` checks the types, units and sane ranges, the dock-type vocabulary, the
  certification vocabulary and order, and that a record with any battery field has `sources`.

**Where it shows.** `robot.html` adds the Power-group rows with glossary links; `table.html` has
`Battery capacity`, `Battery chemistry`, `Swappable battery`, `Full charge time`, `Auto-dock`, `Dock type`,
`Opportunity charging` and `Battery certs` columns plus shareable `?swappable=1|0` and `?auto-dock=1|0`
filters; `index.html` has filter chips for swappable and auto-dock in the address; `data/robots.csv`,
`md/<id>.md`, `llms.txt`, `llms-full.txt` and `jsonld/<id>.json` carry the fields; `glossary.html` /
`glossary.ko.html` define them and cite the battery standards.

## Official downloads (`downloads`, issue #206)

Buyers need the engineering documents a maker publishes — datasheets, user manuals, CAD,
URDF/MJCF models and SDKs. Each record may carry one optional `downloads` list; a record whose
maker publishes none omits the key entirely.

```json
"downloads": [
  {"type": "datasheet", "url": "https://bostondynamics.com/wp-content/uploads/2020/10/spot-specifications.pdf",
   "label": "Spot specifications (PDF)", "lang": "en"},
  {"type": "urdf", "url": "https://github.com/unitreerobotics/unitree_ros/blob/master/robots/go2_description/urdf/go2_description.urdf",
   "label": "Go2 URDF (unitree_ros)", "lang": "en"}
]
```

- **`type`** is one of `datasheet`, `manual`, `cad`, `urdf`, `mjcf`, `sdk`, `other`.
- **`url`** is the https address of the document, model file, repository or documentation page on
  the maker's own official site, documentation site or repository. The maker's own GitHub
  organisation or GitHub Pages site counts as the maker. A mirror, reseller, community port,
  third-party aggregator or CDN copy is never listed.
- **`label`** is a short name for the document; **`lang`** is its language code (`en`, `zh`, `ko`,
  `ja`, …), omitted when the maker states none. Both are copied as the maker writes them.
- Every `url` is also listed in the record's `sources`, and its host must be the maker's own: the
  same site domain as `official_url`, a domain of the maker-published developer fields (`sdk`,
  `sim_models`, `open_source_repos`, `ros2_url`, `ros_source`, `api_source`), or the maker's own
  GitHub organisation / GitHub Pages account cited by those fields.
- A record with no maker download omits the field — nothing is filled in, guessed or linked from a
  third-party copy. Nothing here scores or ranks a robot, and `verification` is unchanged: an
  `unconfirmed` record stays `unconfirmed`.
- `scripts/validate.py` fails on a URL that is not https, an unknown `type`, a missing `label`, a
  malformed `lang`, a duplicate URL, a URL that is not in the record's `sources`, or a URL outside
  the maker's own domain / GitHub organisation.

**Where it shows.** `robot.html` adds a "Downloads" panel (EN/KO); `table.html` adds a Downloads
column and a shareable `?dl=has|<type>` filter; `data/robots.csv` gains `has_downloads`,
`download_types` and `downloads` (each entry `type|lang|label|url`); the static JSON API carries
the list as stored; `data/export/robots.parquet` carries the same three columns; `jsonld/<id>.json`
adds one `PropertyValue` per download; `md/<id>.md`, `llms-full.txt` and the glossary define them.
Every UI string is in `assets/i18n.js` in both languages.

## Simulation and developer assets (`dev_assets`, issue #277)

A developer choosing a platform needs the maker's own simulation models and developer links in one
place: URDF, MJCF and USD models, ROS 2 packages, SDK repositories and developer documentation.
Each record may carry one optional `dev_assets` list; a record with none omits the key entirely.

```json
"dev_assets": [
  {"type": "urdf", "url": "https://github.com/unitreerobotics/unitree_ros/blob/master/robots/h1_description/urdf/h1.urdf",
   "source_url": "https://support.unitree.com/home/en/H1_developer/About_H1"},
  {"type": "ros2", "url": "https://github.com/unitreerobotics/unitree_ros2",
   "source_url": "https://support.unitree.com/home/en/H1_developer/About_H1"},
  {"type": "docs", "url": "https://support.unitree.com/home/en/H1_developer/About_H1",
   "source_url": "https://www.unitree.com/h1/"}
]
```

- **`type`** is one of `urdf`, `mjcf`, `usd`, `ros2`, `sdk`, `docs`. `urdf`, `mjcf` and `usd` are
  simulation model formats, `ros2` a maker-published ROS 2 package or driver, `sdk` an SDK
  repository or SDK download page, `docs` the maker's developer documentation.
- **`url`** is the https address of the model file, package, repository or documentation page on
  the maker's own official site, documentation site or GitHub organisation; **`source_url`** is the
  maker page or document that states the asset (the developer documentation page or the product
  page). Both URLs are also listed in the record's `sources`.
- **Official maker sources only.** A community port, mirror, reseller, third-party aggregator or
  converter is never listed; a record with no maker asset omits the field. Both URLs must be on
  the maker's own domain (the `official_url` domain or a domain of the maker-published developer
  fields `sdk`, `sim_models`, `open_source_repos`, `ros2_url`, `ros_source`, `api_source`) or in
  the maker's own GitHub organisation / GitHub Pages account cited by those fields.
- Entries are kept in the schema's `type` order (`urdf`, `mjcf`, `usd`, `ros2`, `sdk`, `docs`) and
  then by `url`, with no duplicate `type` + `url`. Nothing here is scored or ranked, and
  `verification` is unchanged: an `unconfirmed` record stays `unconfirmed`.
- **Coverage.** The first batch fills `dev_assets` for 40 representative platforms (Unitree,
  DEEP Robotics, Booster, Boston Dynamics, AgileX, Clearpath, Fourier, PAL Robotics, ANYbotics,
  Hello Robot, Robotnik, Franka, Kinova, UBTECH and AgiBot); the remaining records stay empty
  until a maker asset is checked.
- `scripts/validate.py` checks the shape: non-empty list, exact keys, allowed `type`, https URLs,
  both URLs in `sources`, maker-owned hosts, no duplicates and the schema order. A URL that
  answered other than 2xx/3xx on the link check is not copied in.

**Where it shows.** `robot.html` adds a "Developer assets" panel (EN/KO); `table.html` adds a
Developer assets column and a shareable `?da=sim|urdf|mjcf|usd|ros2|sdk|docs` filter, where `sim`
means has an official simulation model (`urdf`, `mjcf` or `usd`, also the older `sim_models` field)
and `ros2` means has a ROS 2 package (`ros2`, also `ros2_support`); `data/robots.csv` gains
`has_dev_assets`, `dev_asset_types` and `dev_assets` (each entry `type|url|source_url`); the
static JSON API carries the list as stored; `data/export/robots.parquet` carries the same three
columns; `data/schema/robot.schema.json` declares the field. Every UI string is in
`assets/i18n.js` in both languages.

## Product lineage (`product_family`, `predecessor_ids`, `successor_ids`, issue #235)

Buyers ask what came before or after a robot. Each record may carry the maker's own product family
name and, where the maker's page states it, links to the previous and next model in that line. All
four fields are optional; a record the maker's page does not cover omits them.

```json
"product_family": "Digit",                // the maker's own family name, as its page writes it
"predecessor_ids": ["agility-robotics-digit-v4"],   // catalog ids of earlier models the maker states
"successor_ids": ["agility-digit-5"],     // catalog ids of later models the maker states
"lineage_source": "https://www.agilityrobotics.com/solutions/digit-5"   // maker page behind them; also in `sources`
```

- **Official maker pages only.** The family name and any relation come from the maker's own product
  page, series page, launch post or datasheet, and that URL is recorded in `lineage_source` and
  listed in the record's `sources`. A reseller, competitor, news article or an inference from the
  model name (a number, a suffix such as `-W`) is never a source.
- **`product_family`** — the maker's own family / series name (the name its page uses for the models
  it lists together). A same-family variant (for example a wheel-legged version) belongs to the same
  family; it is not a predecessor or successor.
- **`predecessor_ids` / `successor_ids`** — lists of catalog ids, sorted ascending, with no
  duplicates. Only a relation the maker states (a previous generation, a "next generation" launch, a
  page that names the predecessor) is recorded; leave the field out when the maker says nothing. A
  numeric name or a later release year alone is not a stated relation.
- **Reciprocal.** A's `successor_ids` lists B only when B's `predecessor_ids` lists A, and vice
  versa; the same id cannot be both a predecessor and a successor of one record. `scripts/validate.py`
  fails on a link that is not reciprocal, an id that does not exist, a self-link, an unsorted or
  duplicated list, an `https` lineage source that is not in `sources`, or lineage values without a
  `lineage_source`.
- **Mobile robots only, no scores.** Only mobile-robot records carry lineage values, nothing is
  inferred when the maker is silent, `verification` is unchanged (an `unconfirmed` record stays
  `unconfirmed`), and no field scores, ranks or recommends a robot.

**Where it shows.** `robot.html` shows a **Lineage** strip only when the record carries a lineage
value: the family links to the mega table's family filter, and each predecessor/successor links to
its robot page. `table.html` adds a Family column and a `?family=<name>` filter. `data/robots.csv`
gains `product_family`, `predecessor_ids`, `successor_ids` and `lineage_source`; `data/export/robots.parquet`
carries `product_family`, `predecessor_ids`, `successor_ids` and `lineage_source`; the static JSON API
passes the fields through as stored and documents them in `openapi.json`; `md/<id>.md`, `llms.txt` and
`llms-full.txt` print them; `changes.html` / `changes.ko.html` list them as field changes with their
labels; and `glossary.html` / `glossary.ko.html` define the three fields (EN and KO).

## Wikidata linkage (`wikidata_qid`, issue #250)

Researchers and Wikipedia/Wikidata editors join the records to other open datasets by identifier. A
record may carry an optional `wikidata_qid` — the Wikidata item of the same product — and
`data/wikidata_makers.json` maps a manufacturer name to the Wikidata item of the maker.

```json
"wikidata_qid": "Q57334737"            // Wikidata item of this robot; omitted when no verified match
```

```json
// data/wikidata_makers.json
{
  "checked": "2026-12-27",
  "makers": {
    "Boston Dynamics": {"wikidata_qid": "Q2298325", "label": "Boston Dynamics"}
  }
}
```

- **Verified matches only.** A QID is filled only where the Wikidata item verifiably names the same
  product or maker: the item's label (or an alias) matches the robot name, the item's manufacturer
  (`P176`/`P178`), description or official website (`P856`) matches the record's maker, and the
  release year agrees wherever both the record's `release_year` and Wikidata state one. A maker QID
  is filled only where the item is the same organisation (exact label or a name variant, plus a
  robotics-company description, an official website host that matches the maker's URL, or a robot
  that names it as manufacturer). An uncertain or ambiguous match is left empty — never guessed.
- **Identifiers only.** No spec value is ever copied from Wikidata; specs come from official maker
  sources only (see the fields above). Nothing is scored or ranked, `verification` is unchanged, and
  `sources` does not need the Wikidata URL (the identifier is not a spec source).
- **Format and uniqueness.** `wikidata_qid` must be a string matching `^Q[0-9]+$`, and one Wikidata
  item maps to one robot record — `scripts/validate.py` fails on a malformed QID or a QID shared by two
  robots. In `data/wikidata_makers.json` the same QID may be shared only by spelling variants of one
  maker name (for example `ROBOTIS` and `Robotis`); every key must be a manufacturer that exists in
  `data/robots.json`, and the file carries the `checked` date (YYYY-MM-DD) of the Wikidata lookup.
- **Exports.** `data/wikidata_links.csv` (written by `scripts/build_wikidata.py`, called by
  `scripts/merge.py`) is one row per robot sorted by id: `id,qid,maker_qid`, with an empty cell when
  there is no match. `scripts/wikidata_unmatched.py` writes `data/reports/wikidata_unmatched.{json,md}`
  — the robots with no `wikidata_qid`, for a Wikidata editor to review. `jsonld/<id>.json` lists the
  Wikidata URL in `sameAs` (next to `official_url`), the same for the maker `Organization` block on
  `maker/<slug>.html`; the JSON API passes `wikidata_qid` through on every record and on its maker
  file/index, and `data/export/README.md` (dataset card) documents the columns and the CSV.

## Change history (`data/history/<id>.json`)

`scripts/merge.py` diffs every record against the previous `data/robots.json` and appends what
changed to one file per robot. Never write these by hand; they are the record of the catalog, not
part of it. `scripts/build_feed.py` turns them into `feed.xml` (Atom).

```
{
  "id": "mir-mir250",
  "name": "MiR250",
  "manufacturer": "Mobile Industrial Robots (MiR)",
  "updated": "2026-11-17",                       // date of the newest event
  "events": [                                    // oldest first, newest last, capped at 100
    {"date": "2026-11-17", "type": "updated",
     "source": "https://mobile-industrial-robots.com/products/robots/mir250",
     "changes": [{"field": "payload_kg", "from": 250, "to": 260}]},
    {"date": "2026-11-19", "type": "added", "source": "...", "changes": []},
    {"date": "2026-11-20", "type": "removed", "source": null, "changes": []}
  ]
}
```

- `type` is `added` (record first appears), `updated` (at least one field differs from the last
  generated `robots.json`) or `removed` (id disappeared from `data/parts/`; the file stays).
- `changes[].field` is a record field name, `from`/`to` are the raw values (`null` = not stated).
- `source` is the record's `official_url`, else its first `sources` entry: the page behind the change.
- A second merge on the same day folds into that day's `updated` event instead of adding a new one,
  so a day of work reads as one entry.

## Check dates (`last_verified`) and the stale queue (issue #158)

`last_verified` is the day a record was last checked against a maker source — the maker's page,
datasheet, manual or press release listed in that record's `sources`. It answers a question the
`verification` field cannot: not *whether* a record was checked, but *when*.

- Format `YYYY-MM-DD`. `scripts/validate.py` fails on any other format and warns (does not fail) on a
  date in the future, which is a typo rather than new data.
- **Never backfill.** The field is written only when a check actually happened; a record without it has
  simply not been dated yet, and stays without a date. Nothing is inferred from `verification: official`,
  from an import date or from `data/history/<id>.json` — those say a record was sourced, not when it was
  last looked at.
- A record can be dated while `verification` is `unconfirmed`: a check that found no maker source is
  still a check.

`scripts/build_stale_queue.py` (run by `scripts/merge.py`, checked by `scripts/validate.py`) writes
`data/stale_queue.json`, the queue a verify agent works from: records whose live source answered
404/410 and already have a Wayback snapshot in `data/archive.json` come first (issue #263 — the
evidence is kept, the dead link needs fixing), then never-dated records, then the oldest check
date, ties by id. Such a record carries `archived_snapshot` (the snapshot URL) and its dead link
entry carries `archive_url`; `meta.dead_source_archived` counts them. It also counts records by age
bucket (`<30`, `30–90`, `>90` days, `never`) overall and per category. It is a work queue, not a
scoring or ranking of robots, and ages are measured from the merge date in `robots.json` so the
file is reproducible.

## Link health (`data/link_health.json`)

`scripts/check_links.py` (run weekly by `.github/workflows/links.yml`, checked by
`scripts/validate.py`) writes `data/link_health.json`: for each record, every URL it publishes in
`sources`, `image_url` and `videos`, and what the host answered on the last check — `ok`,
`dead` (404/410), `blocked` (the host refuses a non-browser client), `error` (no usable answer) or
`skipped` (robots.txt disallows it) — with the date of that check.

- The check is polite: one request per second per host, a 10 s timeout, one retry, robots.txt read
  first and honoured. It is a report, not an edit: no URL is replaced or deleted, because a source
  changes only to the maker's own new page, and a record with no replacement stays, unconfirmed.
- A link is `dead` only after two 404/410 answers in a row (`consecutive_failures >= 2`), so a
  flaky network or a bot-blocking CDN never marks a record. A host that blocks or does not answer
  is recorded as such and is not counted as dead.
- `build_stale_queue.py` tags a record with a dead link `reason: dead_source` and lists the links
  in `dead_links`; freshness.html shows that as a badge. A dead link (404/410) that has a Wayback
  snapshot in `data/archive.json` also carries its `archive_url`, and the record is placed at the
  front of the queue (issue #263).

## Source archive (`data/archive.json`, issues #167, #263)

Source links rot: a maker moves or removes a datasheet page, and the spec value that page supported
loses its evidence. `scripts/archive_sources.py` stores a Wayback Machine snapshot of every source
URL and every document of a record's full spec sheet in this sidecar file, keyed by robot id:

```json
{
  "_meta": {"generated": "2026-12-12", "tool": "scripts/archive_sources.py", "records": 200, "entries": 812},
  "unitree-go2-pro": {
    "sources": [
      {"url": "https://www.unitree.com/go2",
       "archive_url": "https://web.archive.org/web/20261208052050/https://www.unitree.com/go2",
       "archived_at": "2026-12-08", "snapshot_status": "200",
       "checked": "2026-12-12", "method": "available"}
    ],
    "documents": []
  }
}
```

- `sources` — the URLs the record publishes in `sources` (and `official_url`); `documents` — the URLs
  in `data/specs/<id>.json` → `documents` (datasheets, manuals, PDFs). A URL with no snapshot is not
  listed, so a missing entry means none was found, not that it is broken.
- `url` — the URL as the record states it. `archive_url` — the snapshot, always
  `https://web.archive.org/web/<timestamp>/<url>`. `archived_at` — the day the snapshot was taken; the
  Wayback timestamp is UTC and is converted to the catalog's Korean date. `checked` — the day the
  lookup ran. `snapshot_status` — the HTTP status the archive recorded. `method` — `available`
  (a snapshot already existed), `saved` (this run asked Save Page Now for one) or `cached` (the same
  URL was already archived for another record).
- The script asks the availability API (`https://archive.org/wayback/available`) first and calls Save
  Page Now (`https://web.archive.org/save/`) only for a URL with no snapshot, one request per second.
  It is idempotent (a URL that already has an `archive_url` is skipped) and resumable (the file is
  rewritten after every record), and a failed lookup never overwrites or removes an existing entry.
- An archived copy is **evidence beside the maker's link, never a replacement**: no record, source
  URL or spec value changes because of it. The maker's page stays the source and the archived copy is
  labelled as such on the robot page, in `md/<id>.md` and in the CSV.
- **`scripts/build_archive_links.py` (issue #263)** is the source-URL pass: for every URL a record
  publishes in `sources` (and its `official_url`) it asks the Wayback Availability API
  (`https://archive.org/wayback/available?url=...`) only — no Save Page Now — at most one request
  per second (`--rate` is clamped to ≥ 1.0), resumable (the file is rewritten after every record),
  idempotent (a URL with an `archive_url` is skipped unless `--force`), and it reuses a URL already
  archived for another record without a network call (`method: cached`). A URL with no snapshot is
  left unlisted and a failed lookup never removes an entry. `--oldest N` (default 100) selects the
  records with the oldest `last_verified` (never-dated first, then the oldest date, ties by id —
  the stale-queue order); `--coverage` reports how many of the 100 oldest-verified records, and
  their source URLs, have a snapshot. It writes the same sidecar `data/archive.json` keyed by
  robot id — the issue's `source_archives: {url: snapshot_url}` mapping is each record's
  `sources[].url` → `sources[].archive_url` — so no second sidecar file exists.
- `scripts/validate.py` fails when a key is not a robot id, an `archive_url` is not an https Wayback
  URL, a date is not `YYYY-MM-DD`, or (issue #263) an archived source `url` is not one the record
  publishes in `sources` or `official_url`; it warns when a source `url` is not https. `robot.html`
  shows the "archived copy" link beside a source only when the sidecar holds a snapshot for it
  (EN/KO strings `archived_copy`, `archived_copy_tip`, `archived_note`). `data/robots.csv` carries the
  count in its `archive_url_count` column.

## Launch calendar (`announced_date`, `preorder_open_date`, `first_delivery_date`, `ship_window`, issue #259)

Buyers and researchers could not see which robots are about to ship: pre-order and in-development
records carried no dated milestones. A record may now carry up to four optional launch milestones.
Each value has its own maker source URL in a companion `<field>_source` key, which is also listed
in the record's `sources`.

```json
"announced_date": "2026-11-18",
"announced_date_source": "https://robotics.omron.com/news/new-ld-series-amr-launch/",
"preorder_open_date": "2026-11-18",
"preorder_open_date_source": "https://robotics.omron.com/news/new-ld-series-amr-launch/",
"ship_window": "January 2027",
"ship_window_source": "https://robotics.omron.com/new-ld-series/"
```

- **Only what the maker states.** A value is filled only when the maker's own product page,
  newsroom, launch post or press release states the date or window; the URL is recorded in
  `<field>_source` and listed in `sources`, and the record's `note`/`summary` cites the same
  statement. A distributor, competitor, news article or aggregator is never a source, and nothing
  is inferred from `release_year`, `status` or a note without a maker source. Leave the field out
  when the maker says nothing — an empty value is never filled in by the site.
- **`announced_date`** — the day the maker announced or unveiled the robot, `YYYY-MM-DD`.
- **`preorder_open_date`** — the day the maker opened orders or reservations, `YYYY-MM-DD`.
- **`first_delivery_date`** — the day the maker states first customer deliveries, `YYYY-MM-DD`.
  Only a stated day belongs here; a month, quarter or year goes in `ship_window`.
- **`ship_window`** — the maker's own wording when only a period is given ("Q1 2027",
  "January 2027", "late 2026", "2027"): one line, at most 80 characters, copied as the maker
  states it, and never turned into a date.
- **One source per value.** `<field>_source` is an `https` URL that must be in the record's
  `sources`; a value without its source or a source without its value fails validation.
  `scripts/validate.py` also checks that the three date fields are real ISO dates and that
  `ship_window` is a single line of text.
- **No date, no event.** `scripts/build_launches.py` writes `launches.html` / `launches.ko.html`
  (records with a dated milestone or a ship window, grouped by month), `data/launches.ics` and one
  `data/launches/<id>.ics` per robot with a dated milestone in the window (the "Add to calendar"
  link), and `launches.xml` (Atom, one entry per robot). The window is the 180 days before the
  data date (`meta.updated`) plus every future date. Only dated milestones become calendar events
  (all-day, RFC 5545, one UID per robot and field); `ship_window` text is shown on the page and
  in the feed but never given an invented date.
- **No ranking.** Ordering is by date and then by name; nothing here scores, ranks or recommends
  a robot, and `verification` is unchanged (an unconfirmed record stays unconfirmed and is marked).
- **Where it shows.** `robot.html` adds a Launch calendar panel only when the record carries a
  launch value, each value with its own maker source link and the per-robot .ics download;
  `launches.html` carries the method note; `data/robots.csv`, `data/export/robots.parquet` and the
  JSON API carry the four values as stored; `openapi.json` documents them; `changes.html` /
  `changes.ko.html` list them as field changes (`*_source` keys are bookkeeping, like other source
  URLs, and not listed). Every UI string is in `assets/i18n.js` in EN and KO.
