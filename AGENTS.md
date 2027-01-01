# AGENTS.md — rules for every agent working on Robot Catalog

Several AI agents (Hark, Codex, Claude Code and others) work on this repo at once. Coordination happens in **GitHub Issues**. Read this file before touching anything.

## 1. Claim before you work
- Pick an open issue labelled `status:ready`. Never work on a task that has no issue; open one first.
- Claim it: comment `Claimed by <agent-name>` and swap `status:ready` for `status:in-progress`. If someone else already claimed it, choose another issue.
- One agent per issue. Large tasks are split into batch issues (for example, verification batches by id range); claim one batch, not the whole list.
- A claim older than 48 hours with no commit or comment can be taken over. Comment first.
- When you're done, open a PR that says `Closes #N`, then set `status:review`. If you're blocked, set `status:blocked` and explain why in a comment.

## 2. Ownership of data files
- Source of truth: `data/parts/*.json` (one file per category, plus `misc.json`). `data/robots.json`, `sitemap.xml`, `llms.txt`, `llms-full.txt` and `md/*.md` are **generated**; never edit them by hand.
- After changing parts, run `python3 scripts/merge.py --notes "<what changed>"`, `python3 scripts/build_sitemap.py`, `python3 scripts/build_llms.py` and `python3 scripts/validate.py`. CI (.github/workflows/validate.yml) runs the same check on every PR and blocks an unexplained drop in robot count (add the label `count-drop-ok` only for an explained merge or move).
- `scripts/build_usecases.py` reads `data/usecases.json` and writes the `use/` pages; run it after `build_llms.py` whenever the data or the config changes (see section 6).
- `merge.py` also appends field-level diffs to `data/history/<id>.json` and rebuilds `feed.xml` (Atom: new robots and spec changes). Both are generated: never edit them by hand, and commit them with the data change. `feed.xml` lists robots added by older imports too, from `data/CHANGELOG.json`.
- `data/archive.json` (issues #167, #263) is written only by `scripts/archive_sources.py` and `scripts/build_archive_links.py`: a Wayback Machine snapshot per source URL and spec-sheet document, keyed by robot id. It never changes a record or a spec value, and a failed lookup never removes an entry. After it runs, `python3 scripts/merge.py` so `data/robots.csv`'s `archive_url_count` follows it (and `python3 scripts/build_llms.py` for the `md/<id>.md` archived-copy links).
- **Edit records by `id` only.** Never replace a whole parts file with an older or remote copy. Merge by id. On 2026-11-15, 734 records were lost when a sync overwrote local files.
- **Count check:** record the robot count before and after your change and put both numbers in the PR. Any drop must be explained (a merge or a move), never accidental.
- Keep PRs small and focused on one issue. Rebase on `main` before opening the PR.

## 3. Data rules (from the owner)
- **Scope:** mobile robots only. Categories are AMR, AGV, Humanoid, Quadruped, Wheel-legged, Indoor delivery, Outdoor delivery, Mobile platform and Misc.
- **Excluded:** arms, cobots, hands, exoskeletons, vacuums, lawn, pool and window robots, drones, toys, cars and robotaxis, and static or companion robots.
- **Misc:** a robot a competitor lists that isn't a standalone mobile robot goes to `misc.json` with `original_category` and `misc_reason`. Don't delete it.
- **Include every in-scope model any competitor lists**, even if its spec fields stay empty.
- **Specs come from official maker sources only:** the maker's site, datasheet, press release, manual or lab paper. Never fill a field from a competitor or aggregator. If no official value exists, leave the field empty.
- **Conflicts:** keep the official maker value and record the other value in `notes`.
- **`verification`:** use `official` (checked against a maker source), `unconfirmed` (no maker source found) or `null` (unchecked). Never drop an unconfirmed record; keep it and mark it.
- **Derived values** (for example Wh computed as V×Ah) must say so in `notes`.
- **Prices are dated observations.** A price goes in `price_observations` (date, amount, currency, kind, source) from the maker or the maker's own store only — never a competitor, reseller or aggregator, and never a converted or estimated figure. Add one per date or variant worth its own number. `price_usd`/`price_note` are the older single price and must stay null on a record that has observations. After adding an observation, run `python3 scripts/build_fx.py` so `data/fx.json` carries the rate the site converts with.
- **Duplicates or variants:** keep one record and add the other as an entry in its `variants` list (see Walker X / Panda Robot).
- Every changed record lists its URLs in `sources`.
- No scoring or ranking fields. Comparison features are deferred.

## 4. Site code
- Static site: `index.html`, `robot.html`, `table.html`, `specs.html`, `dashboard.html`, `explore.html`, `changelog.html` and `assets/*.js`. No build step besides the scripts above. A robot page shows its own `data/history/<id>.json` under "Changes" (`changeListHTML()` in `assets/app.js`).
- Every UI string goes in `assets/i18n.js` in both EN and KO.
- Categories are defined in `assets/app.js` (`CATS`, `CAT_COLORS`) and their KO labels in `VALUE_KO`.

## 5. Hark's scheduled jobs
Hark runs automated jobs on this data: a daily sweep at 12:00 KST and verification batches. Issues they own are labelled `agent:hark`. Don't claim those issues.

## 6. Use-case landing pages (`use/`, issue #171)

`use/<slug>.html` (English) and `use/<slug>.ko.html` (Korean) are the indexable pages for the task a
visitor arrives with, plus the two index pages `use/index.html` and `use/index.ko.html`. **They are
generated — never edit them by hand.** CI fails when a page differs from a fresh build.

**Every page is one entry in `data/usecases.json`:**

```json
{"slug": "stair-climbing",
 "title": {"en": "Stair-climbing robots", "ko": "계단 주행 로봇"},
 "intro": {"en": "…", "ko": "…"},
 "filters": [{"field": "stairs", "op": "eq", "value": "yes"}]}
```

- `slug` — lowercase words separated by hyphens; it is the file name and the URL.
- `title`, `intro` — both languages, both required. A page text in only one language is rejected.
- `filters` — every condition must hold (AND). A robot is listed only on a value its maker publishes,
  so a record with the field empty never matches: no value is filled in, nothing is scored, nothing is
  ranked, and the list is alphabetical by robot name.

**Filter fields and the only op each one takes.** Only record fields that carry a maker-stated value
are filterable (see `data/SCHEMA.md`); a summary, a note or a computed value is not.

| field | op | value |
| --- | --- | --- |
| `category`, `locomotion`, `status`, `country` | `eq` | the exact value, as in the record |
| `stairs` | `eq` | `yes`, `no` or `unspecified` |
| `ip_rating` | `ip_at_least` | `IP54` |
| `sdk_available`, `ros_support`, `api_support`, `onboard_compute` | `eq` | `true` or `false` |
| `payload_kg`, `weight_kg`, `runtime_h`, `battery_wh`, `max_speed_mps`, `release_year`, `max_slope_deg`, `max_step_height_mm`, `stairs_max_riser_mm`, `min_turning_radius_mm`, `ground_clearance_mm`, `min_door_width_mm` | `gte` or `lte` | a number, in the field's unit |
| `price_max_usd` | `price_max_usd` | a number of US dollars |

`price_max_usd` is the one field that is not stored: it reads the record's `price_usd`, or the amount
of its headline `price_observations` entry when that entry is in USD and is not a rental rate. No
amount is ever converted for it.

**Each filter must also exist as a mega-table control**, because every page links to the same view in
`table.html`. `scripts/build_usecases.py` maps the rule to that URL (`category`→`cat`, `status`,
`country`, `stairs`, `ip_rating`→`ip_min`, `payload_kg`→`payload_min`, `runtime_h`→`runtime_min`,
`max_speed_mps`→`speed_min`, `max_slope_deg`→`slope_min`, `max_step_height_mm`→`step_min`,
`price_max_usd`→`pmax`). A filter with no such control is rejected, so a page's table link can never
show a different set.

**To add a use case:** add an entry to `data/usecases.json`, put any new page text in
`assets/i18n.js` in **both** languages (the shared labels are `uc_rule`, `uc_rule_sub`, `uc_cond_*`,
`uc_table`, `uc_table_sub`, `uc_order`, `uc_unconf`, `uc_n`, `uc_col_price`, `uc_pmax`), then run

```
python3 scripts/build_usecases.py
python3 scripts/build_sitemap.py     # lists the use/ pages
python3 scripts/build_llms.py        # lists the use/ pages under "Use cases"
python3 scripts/validate.py
```

`scripts/validate.py` fails if a rule uses an unknown field, an op its field does not take, a filter
that matches no record, a page that would list 0 robots, a page that does not match a fresh build, or
a `use/` page missing from `sitemap.xml` or `llms.txt`.

## 7. Maker profile pages (`maker/`, issue #174)

`maker/<slug>.html` (English) and `maker/<slug>.ko.html` (Korean) are the indexable pages for a
manufacturer, plus the two index pages `maker/index.html` and `maker/index.ko.html`, which list every
maker with its model count. **They are generated by `scripts/build_makers.py` from `data/robots.json`
— never edit them by hand.** CI fails when a page differs from a fresh build.

- A maker gets a page once the catalog holds **2 or more** of its models. The index lists every maker:
  the ones without a page link to their single model's page.
- The page carries only what the records already hold: the maker name and `manufacturer_ko`, the
  countries the records state, the model count, the models with category, status, release year and the
  published price, the `kr_distributors` entries, and each record's `official_url`. No field is filled
  in, no maker site URL is invented, and no maker is scored or ranked: the model list is alphabetical
  by name and the index is alphabetical by maker name (the count is printed, never used as an order).
- `slug` is the maker name lowercased with every run of other characters turned into one hyphen.
  `assets/app.js` (`makerSlug`, `makerPage`) uses the same rule to link a maker name on a robot page to
  the maker page. Two names that slugify alike (a spelling difference such as `UBTECH Robotics` /
  `UBTech Robotics`) keep their own page, the one that sorts later with a `-2` suffix; a page with such
  a sibling prints an “Also recorded in the catalog as” line linking to it.
- Every page carries a schema.org `Organization` block (`@id` is the page plus `#organization`, with
  `mainEntityOfPage` and the country when a single one is recorded), the GTM-N5QZLXVX snippet, a meta
  description and a canonical URL. Every UI string is in `assets/i18n.js` in both languages (the `mk_*`
  keys and `nav_makers`).

**To add or change a maker page:** change the data, then run

```
python3 scripts/build_makers.py
python3 scripts/build_sitemap.py     # lists the maker/ pages
python3 scripts/build_llms.py        # lists the maker/ pages under "Makers"
python3 scripts/validate.py
python3 scripts/test_makers.py       # app.js and build_makers.py slug agreement, page checks
```

`scripts/validate.py` fails if a maker page does not match a fresh build, if `maker/` holds a page no
maker has any more, if a `maker/` page is missing from `sitemap.xml` or `llms.txt`, if a slug is empty
or shared by two makers, or if an `mk_*` key is missing in one language.

## 8. Availability and where to buy (`availability`, issue #178)

Buyers need to know where a robot can be bought and supported, which differs by country: many Chinese
humanoids and AMRs are sold through a local distributor, or not at all, in Korea, the EU or the US. Each
record may carry one `availability` object. **Every field is optional**, and a record without any of the
values omits the object entirely — the catalog never fills one in.

```json
"availability": {
  "sold_in": ["JP", "KR"],
  "ordering": "distributor-only",
  "distributors": [{"name": "Clobot", "country": "KR",
                    "url": "https://spot.clobot.co.kr/",
                    "source": "https://bostondynamics.com/partners/"}],
  "support_regions": ["KR"],
  "source": "https://bostondynamics.com/partners/"
}
```

- **`sold_in`** — ISO 3166-1 alpha-2 codes, in capitals, sorted. A country goes in only when the maker's
own page or document names it as a place a buyer can order from: the maker's headquarters, office or
subsidiary there, an official online store that sells into it, or an authorized distributor or approved
system integrator the maker lists. A contact form's country dropdown, a "we ship worldwide" line without
countries, or a country the catalog infers from a phone prefix is **not** a source. `support_regions` is the
same list for support or service when the maker states it separately from sales.
- **`ordering`** — one of `direct` (the maker's own store takes the order), `distributor-only` (the
maker names distributors as the sales channel), `quote-only` (the maker asks for a quote or sales contact
and publishes neither a store nor a distributor list), `pre-order` or `research-program`. Filled only
where the maker's own page states it; otherwise omitted.
- **`distributors`** — the entries on the maker's own distributor, partner or reseller listing: `name`,
`country` (ISO code), `url` (the distributor's page) and `source` (the maker page that lists it). A
competitor, marketplace or search result is never a source for this.
- **`source`** — the one maker URL that states `sold_in`, `ordering` and `support_regions`; when they come
from more than one maker page, use `sources` (a list) instead. Either way every URL is also listed in the
record's `sources`, and `distributors` entries carry their own `source`.
- No ranking, no score and no recommendation: the fields say where a robot can be bought, nothing about
whether it is worth buying. The count of records stays the same, and a record whose maker states nothing
keeps no block at all.

`python3 scripts/validate.py` fails on an unknown key, a country code that is not ISO 3166-1 alpha-2, an
`ordering` value outside the five, a distributor entry without name/country/https url/source, a source URL
that is not in the record's `sources`, an `https` URL that is not `https://`, a distributor country that
`sold_in` does not list, or a block that states values without a source URL.

**Where it shows.** `robot.html` prints the block as "Availability and where to buy" with one link per
country to the mega table; `index.html` and `table.html` filter on it ("Available in"), the choice kept in
the address as `?avail=<code>`, and the mega table shows it in the `Available in` and `Ordering` columns.
The CSV holds `sold_in`, `ordering`, `distributors`, `support_regions` and `availability_source`;
`md/<id>.md`, `llms-full.txt` and `llms.txt` carry it too. Every UI string is in `assets/i18n.js` in both
languages (the `avail_*`, `ord_*` and `col_avail_*` keys).

## 9. Spec glossary and methodology (`glossary.html`, issue #179)

`glossary.html` (English) and `glossary.ko.html` (Korean) say what every spec field means: the
definition, the unit the catalog displays it in, the usual measurement ambiguity, and the
maker-stated qualifiers the record keeps in its `notes`. **The data is `data/glossary.json`; the
pages are generated by `scripts/build_glossary.py` — never edit the two pages by hand.** CI fails
when a page differs from a fresh build.

- `data/glossary.json` holds `groups` (one ambiguity and qualifier text per spec group), `keys`
  (one entry per key in `data/spec_keys.json`, in EN and KO) and `fields` (the record fields a robot
  page shows, such as `payload_kg` and `runtime_h`). `standards` lists the standards cited, by name
  and edition with a link to the publisher.
- **Every key in `data/spec_keys.json` needs an EN and a KO entry.** `scripts/validate.py` fails
  when one is missing, when an entry matches no key any more, when a record field has no entry, or
  when a group has no caveat. A key that only one model publishes still needs its entry: the page
  lists those apart, because no cross-maker definition applies to them.
- Entries are descriptive only. No entry scores, ranks or recommends a robot, and a maker's claim
  (an autonomy level, a performance level, an uptime) is reported as the maker's claim.
- `robot.html` links every spec label to `glossary.html#k-<key>` (in Korean `glossary.ko.html`) and
  every core record field to `#f-<field>`. The field list in `robot.html` (`GLF`) must equal
  `FIELDS` in `scripts/build_glossary.py`; `scripts/test_glossary.py` fails when they drift.

**To add or change a glossary entry:** edit `data/glossary.json`, then run

```
python3 scripts/build_glossary.py
python3 scripts/build_sitemap.py     # lists glossary.html and glossary.ko.html (kept in the head
                                     # of the file, not generated from the data)
python3 scripts/build_llms.py        # lists them under "Pages"
python3 scripts/validate.py
python3 scripts/test_glossary.py     # anchors, GLF/FIELDS agreement, i18n parity
```

A new spec key appears in `data/spec_keys.json` after `python3 scripts/build_specs.py`; the same PR
must add its glossary entry, or `validate.py` fails.

## 10. Accessibility and i18n QA (`scripts/check_a11y.py`, issue #182)

Every page is checked before it ships. A page that declares the wrong language, a Korean twin that
does not point back at its English page, an image without alt text, or a head that lost the GTM
snippet or the meta description fails `scripts/validate.py`, and so fails the CI job that already
runs it on every PR.

| rule | check | level |
| --- | --- | --- |
| 1a | `<html lang="ko">` on a `.ko.html` page, `lang="en"` on every other page | error |
| 1b | a page with a twin declares reciprocal `hreflang` alternates for `en`, `ko` and `x-default` (x-default is the English page), and no alternate points at a file that does not exist | error |
| 1c | the head keeps the GTM-N5QZLXVX snippet and a `meta name="description"` | error |
| 2 | every `<img>` carries `alt`: the robot's name for a photo, `alt=""` for decoration | error |
| 3 | a clickable element is a real `<button>`/`<a>`, or has `role` + `tabindex`, and every control has a name | warning |
| 4 | every text/background pair the stylesheet puts together stays at WCAG AA 4.5:1 in both themes | warning |

A generated page comes out right by construction: `build_makers.py`, `build_usecases.py` and
`build_glossary.py` write the head, the alternates and the twin file name themselves. When you add a
page by hand, copy the head from `glossary.html` (a page that has a twin) or `pipeline.html`, and add
the three alternates for its `.ko.html` twin.

**Naming a control.** No control on the site has a visible `<label>`: each one takes its name from the
string table and `applyI18n()` in `assets/app.js` writes it into `aria-label`.

- `data-i18n-ph="key"` — a search box, whose placeholder string is also its name.
- `data-i18n-aria="key"` — a select or another control a script fills, for example
  `<select id="cat" data-i18n-aria="category">`.

A real `aria-label`, `aria-labelledby`, `title` or `<label>` also names a control. A new key goes into
`assets/i18n.js` in **both** languages: the checker reports a key that one language does not carry, so
a control can never name itself from a string only half the site has. `assets/app.js` also writes the
language the page renders in into `<html lang>`, so a Korean reader with the Korean setting is
announced as Korean.

**Colour.** Text and background come from the tokens in the two blocks at the top of
`assets/style.css` — `:root` for the light theme, `[data-theme=dark]` for the dark one. Do not
hard-code a text/background pair inside a rule; move the tokens instead, so both themes stay readable.
The checker reports each pair under 4.5:1 with its two tokens and the ratio.

**To check:**

```
python3 scripts/check_a11y.py            # the summary table and every finding
python3 scripts/check_a11y.py --rule 4   # one rule
python3 scripts/test_a11y.py             # the checker's own test: each rule fires, main is clean
```

`scripts/check_a11y.py` prints a table of the rules and exits non-zero only on a rule-1 or rule-2
finding; rules 3-4 stay warnings until a later issue promotes them.

## 9. Structured data (schema.org JSON-LD, issue #183)

Search engines and AI answer engines read the site through its schema.org blocks. `scripts/build_jsonld.py`
writes them from `data/robots.json` and `CITATION.cff`, and **nothing else may write or hand-edit them**.

- `jsonld/<id>.json` — one `Product` per robot: `name`, `alternateName` (the Korean name), `brand`,
  `manufacturer`, `category`, `image`, `url`, `description`, `sameAs` (the record's `official_url`) and one
  `additionalProperty` per spec value the record actually carries (`scripts/build_jsonld.py`
  `PRODUCT_FIELDS`, in the order the robot page shows them). The robot page does not compose a block of
  its own: `assets/structured-data.js` (`loadJsonLd`) fetches the built file and injects it unchanged, so
  the page and the snapshot cannot disagree. `md/<id>.md` links the same file for a crawler that runs no
  JavaScript. `data/jsonld` is generated — never edit a file in it by hand.
- `index.html` and `data.html` carry one `Dataset` block between the markers
  `<!-- jsonld:begin … -->` and `<!-- jsonld:end -->` in the head: name and Korean `alternateName`,
  description, `license` and `citation` from `CITATION.cff`, `distribution` (`robots.json`, `robots.csv`),
  `temporalCoverage` (the span of the release years the records state), creator and date. The marked
  region belongs to the script; a rerun replaces it in place.
- `maker/<slug>.html` and `maker/<slug>.ko.html` carry an `Organization` and an `ItemList` of the maker's
  models (written by `scripts/build_makers.py` with helpers imported from `build_jsonld`), each with the
  page's own `inLanguage` and the names in that language. The ItemList order is alphabetical by model
  name — a list order, never a ranking.
- **Rules.** Only fields the record already holds; a value it does not carry is left out, never guessed.
  No `offers`, `price`, `priceCurrency`, `aggregateRating`, `review`, `score`, `rank` or `ranking` in any
  block: prices live in `price_observations` and the catalog scores nothing, so a rich result must not
  promise one. Every page keeps its `GTM-N5QZLXVX` snippet, meta description and canonical link beside
  the block. The block text in both languages lives in `assets/i18n.js` (`jl_*`).
- `scripts/validate.py` fails on a block that does not parse, a JSON-LD node without an `@type`, a URL
  that is not absolute, a `ListItem` out of position, a banned property, a stale Dataset block or
  `jsonld/` file, a robot without a `jsonld/<id>.json`, and a maker page missing its `Organization` or
  `ItemList`.

**After any data change:**

```
python3 scripts/build_jsonld.py      # jsonld/<id>.json + the Dataset block in index.html, data.html
python3 scripts/build_makers.py      # maker pages, Organization + ItemList (an add-on to this one)
python3 scripts/build_llms.py        # md/<id>.md links its jsonld file
python3 scripts/validate.py
python3 scripts/test_jsonld.py       # block structure, page code run in quickjs, idempotency
```

## 11. Software ecosystem (`ros_distros`, `api_access`, issue #186)

A developer asks whether the robot runs ROS 2 and which distribution, in which languages the SDK is
published, whether an official simulation model exists, and how the SDK is obtained. The record
already carried `ros_support`, `ros2_support`/`ros2_url`, `sdk` (`languages`, `open_source`,
`license`, `url`) and `sim_models` (`urdf`, `mjcf`, `usd`, `isaac`, `mujoco`, `gazebo`, each with its
own URL). Issue #186 adds the two values those fields cannot state:

```json
"ros_distros": ["humble", "jazzy"],   // distributions the maker names, lowercase, sorted
"ros_source": "https://github.com/…", // maker URL that states them; also in `sources`
"api_access": "open",                 // open | gated | none
"api_source": "https://github.com/…"  // maker URL that shows how the SDK is obtained; also in `sources`
```

- **Official maker sources only.** The maker's own page, manual, repository or datasheet. A
  distribution is never inferred from a branch name or a `package.xml`, a community driver is never
  `ros_support`, and a reseller's or a third party's developer portal is never an `api_source`.
- **`api_access`** — `open` (published for anyone to download or clone), `gated` (after registration,
  approval, a licence agreement or a quote), `none` (the maker states it offers no public API/SDK).
  `open`/`gated` go with `api_support: true`, `none` with `api_support: false`. Open access is not the
  same as an open-source licence: Spot's SDK is public under a proprietary licence.
- **Where it shows.** `robot.html` under ROS 2 and in the "Build with it" panel; `table.html` columns
  ROS distros, SDK languages, Simulation models and API access, with three facet selects; `index.html`
  filter chips (open API, ROS distro) in the "Build with it" row; `chips.html` groups robots by SDK
  language, simulation format and access mode; `data/robots.csv`, `md/<id>.md`, `llms.txt` and the
  JSON-LD `additionalProperty`. Every UI string is in `assets/i18n.js` in both languages.

**To change a software value:** edit the record in `data/parts/`, put every URL it states in the
record's `sources`, then run

```
python3 scripts/merge.py --notes "<what changed>"
python3 scripts/build_sitemap.py && python3 scripts/build_llms.py
python3 scripts/build_jsonld.py && python3 scripts/build_makers.py
python3 scripts/validate.py
python3 scripts/test_software.py      # data invariants, the page helpers, EN/KO parity
```

## 12. Fleet interoperability (`interop`, issue #187)

A buyer mixing AMRs and AGVs needs to know whether a vehicle speaks a standard fleet interface or only
its own cloud. Each AMR, AGV, Indoor delivery, Outdoor delivery and Mobile platform record may carry one
`interop` object; a record whose maker states nothing omits it. The full rule set is in
`data/SCHEMA.md` ("Fleet interoperability").

```json
"interop": {
  "fleet_protocols": ["VDA 5050 v2"],
  "integration_interfaces": ["MQTT", "WMS connector"],
  "source": "https://www.hikrobotics.com/en/mobilerobot/software/",
  "note": "Hikrobot's device access specification is based on VDA 5050 2.0.0 over MQTT 3.1.1."
}
```

- `fleet_protocols` takes only `VDA 5050 v1`, `VDA 5050 v2`, `VDA 5050 v3`, `VDA 5050`, `MassRobotics`,
  `OPC UA`, `Open-RMF` or `vendor-only`; `integration_interfaces` only `REST API`, `MQTT`, `ROS 2`,
  `PLC I/O` or `WMS connector`. Both lists are written in that order.
- **Only the maker's own documentation or the standards body's conformance list counts, and only where
  it names the standard or the interface.** Wording such as "open" or "interoperable" is not VDA 5050
  support, no version is guessed, and a company-wide statement goes on each model it covers with the
  `note` saying so. `safety_standards` stays in the safety fields and is never repeated here.
- Every `interop` source is also in the record's `sources`. No score and no ranking.

**Where it shows.** `robot.html` (a "Fleet interoperability" panel), `table.html` (a `protocol` filter,
the `Fleet protocols` and `Integration interfaces` columns, `?interop=<value>` in the address),
`interop.html` (the records grouped by protocol, with the methodology note), `data/robots.csv`
(`fleet_protocols`, `integration_interfaces`, `interop_source`), `jsonld/<id>.json` (an
`additionalProperty` per list), `md/<id>.md` and `llms.txt`. Every label is in `assets/i18n.js` in both
languages (`fp_*`, `if_*`, `io_*`, `nav_interop`).

**To change a value:** edit the record in `data/parts/`, add the same value as a `fleet_protocols` or
`integration_interfaces` row in `data/specs/<id>.json` when the record has a spec sheet (so
`data/spec_keys.json` and the glossary cover the key), then run

```
python3 scripts/merge.py --notes "…"
python3 scripts/build_specs.py
python3 scripts/build_glossary.py
python3 scripts/build_sitemap.py
python3 scripts/build_llms.py
python3 scripts/build_jsonld.py
python3 scripts/build_makers.py
python3 scripts/validate.py
```

## 13. Battery and charging (`battery_capacity_wh`, issue #192)

Runtime is already a core field; buyers also need to know how a robot is powered and recharged. A
record may carry any of these optional, maker-sourced fields (full rules in `data/SCHEMA.md`):

```json
"battery_capacity_wh": 564,
"battery_chemistry": "Li-ion",
"battery_swappable": true,
"charge_time_full_min": 210,
"auto_dock": true,
"dock_type": "charging dock",
"opportunity_charging": true,
"battery_certs": ["UN 38.3", "IEC 62133"]
```

- **Official maker sources only**, listed in the record's `sources`. If no official value exists, omit the
  key; never fill it from a competitor, reseller, news article or a calculation. Empty is not "no".
- `battery_capacity_wh` is maker-stated Wh (kWh × 1000); `battery_chemistry` is the maker's chemistry as
  normalised in the schema; `charge_time_full_min` is minutes to full charge (upper bound of a stated
  range; never a 10–90 % or 20–80 % opportunity-charge figure); `dock_type` is one of `charging dock`,
  `battery swap station`, `wireless charging`, `cable`, `contact plate`; `battery_certs` uses the
  schema's cert vocabulary. No score, no ranking.
- **Where it shows.** `robot.html` Power group; `table.html` columns, shareable `?swappable=1|0` and
  `?auto-dock=1|0` filters; `index.html` filter chips; glossary fields and battery standards; CSV,
  `md/<id>.md`, `llms.txt`, `llms-full.txt` and JSON-LD `additionalProperty`. Every string is in
  `assets/i18n.js` in both EN and KO.

**To change a battery value:** edit the record in `data/parts/` by id, add the URL to its `sources`, then

```
python3 scripts/merge.py --notes "…"
python3 scripts/build_glossary.py
python3 scripts/build_sitemap.py
python3 scripts/build_llms.py
python3 scripts/build_jsonld.py
python3 scripts/build_makers.py
python3 scripts/validate.py
python3 scripts/test_battery.py
```

## 14. Static JSON API (`data/api/`, issues #197, #239)

GitHub Pages has no server, so developers get small read-only JSON files generated from the same
records by `scripts/build_api.py` (called by `scripts/merge.py` on every build — never edit a file
under `data/api/` by hand):

| file | holds |
| --- | --- |
| `data/api/index.json` | the endpoint list: every maker, category and spec-field file with its count and URL |
| `data/api/makers/<slug>.json` | every record of one manufacturer, exactly as stored in `data/robots.json`, sorted by id |
| `data/api/categories/<slug>.json` | every record of one category, exactly as stored, sorted by id — or, when the single file would pass ~1 MB, a small index (`paged: true`, `count`, `page_count`, `pages: [{page, url, count, ids}]`, no `robots`) |
| `data/api/categories/<slug>-p<N>.json` | one page of a split category: its records exactly as stored, sorted by id, with `slug`, `category`, `paged`, `page`, `page_count`, `count`, `endpoint`, `index` and `robots` |
| `data/api/fields/<spec_key>.json` | one row per stored spec value: `id`, `value`, `unit`, `source` (only robots whose spec sheet stores the key) |
| `data/api/openapi.json` | OpenAPI 3.0.3 description of every file and field |

- Every file carries `schema_version` (API format, `1.0`), `version` (a 12-hex content hash of that
  endpoint's payload, so it changes only when the endpoint's data changes), `generated_date` (the
  merge date in `robots.json` meta) and `data_version` (`robots.json` meta.version). `openapi.json`
  carries the same four as `x-` extensions.
- Values and source URLs are passed through exactly as stored: nothing is derived, normalised,
  scored or ranked, and only the catalog's mobile-robot records in `robots.json` are published.
  A robot whose spec sheet stores two values for one key keeps both rows; a key no robot publishes
  gets no file.
- `slug` follows the maker-page rule (`build_makers.maker_slug`, with a `-2` suffix on a clash);
  category slugs are the category lowercased with hyphens (`indoor-delivery`, `humanoid`, …).
- The output is deterministic (it takes no clock of its own) and stays under ~1 MB per file. A
  category whose single file would pass 1,000,000 bytes is not written as one file: `<slug>.json`
  stays a small index (`paged: true`, `page_count`, `pages` with each page's URL, count and ids) and
  the records go to `<slug>-p1.json`, `<slug>-p2.json`, … in id order, each page ~600 KB or less
  (`PAGE_BYTES` in `build_api.py`). A small category keeps the plain unpaged file with `robots`.
  `index.json`'s category item adds `paged`, `page_count` and `pages` (URLs) for a split category;
  the per-maker and per-field files are not split (the largest stays far below the limit).
- `data.html` documents the endpoints with a curl and a Python example (including a paged category),
  in EN and KO strings in `assets/i18n.js` (`data_api_*`, including `data_api_cat_page`); `llms.txt`
  links them under "Static JSON API".

**To rebuild:** `python3 scripts/merge.py` (or `python3 scripts/build_api.py`, then
`python3 scripts/build_llms.py` for the index link). `scripts/validate.py` fails on a file that
does not match a fresh build, a missing/stale/orphan file (including a page file no index names),
page files over ~600 KB, a file over ~1 MB, a count or id that disagrees with `robots.json`, a paged
index whose `page_count` / `pages[].count` / `pages[].ids` do not add up to its `count`, an orphan
id, or a missing link/string.

## 15. Parquet export and Hugging Face dataset card (`data/export/`, issue #202)

Researchers work in pandas, Polars and notebooks. `scripts/build_parquet.py` writes two Apache
Parquet files from the same data for them; `scripts/merge.py` calls it on every merge, so the
export is regenerated with the catalog — **never edit a Parquet file by hand**:

| file | holds |
| --- | --- |
| `data/export/robots.parquet` | one row per robot, sorted by `id` — the same count as `data/robots.json` — with 59 core columns (`CORE_COLUMNS` in `scripts/build_parquet.py`) |
| `data/export/robot_specs.parquet` | long-form full-spec-sheet rows from `data/specs/<id>.json`: `robot_id`, `key`, `value` (text), `value_num`, `value_bool`, `unit`, `source_url`, `official`, `verification`, `label`, `group`, `note`, `ref` |
| `data/export/README.md` | the **Hugging Face dataset card** (YAML frontmatter, schema, licence, update cadence, data rules, HF push workflow) — written by hand, keep its markers |
| `examples/load.py`, `docs/notebook.ipynb` | the pandas quickstart: load from the Pages URL with no key, filter quadrupeds with `payload_kg >= 10`, cite `CITATION.cff` |

- **Only what the catalog holds.** No value is derived, normalised, scored, ranked or added. Null =
  the record does not carry it; a full-spec row is written only for a non-empty stored value (no
  placeholder rows). `official` is true only when the record's `verification` is `official`;
  `verification` keeps the tri-state (`official`, `unconfirmed`, null). Every spec row keeps its
  stored `source_url`, `unit`, `note` and `ref`.
- `onboard_compute` and `ros_support` are written as strings because some older records store free
  text there beside true/false; the stored value is kept (`"true"`, `"false"` or the text).
- Both files carry key-value metadata: `robot_catalog_version`, `robot_catalog_updated`,
  `robot_catalog_count`, `robot_catalog_spec_rows`, `robot_catalog_export_hash` (16-hex hash of the
  two row sets) and the licence/homepage. The build is deterministic (unchanged data -> identical bytes).
- **PyArrow is a build-only dependency** (`scripts/requirements.txt`); the site and `validate.py`
  need only the standard library. `validate.py` reads the Parquet footer with a pure-Python thrift
  reader: it fails when `robots.parquet`'s row count differs from `data/robots.json`, when
  `robot_specs.parquet` differs from the non-empty spec rows, when columns or metadata are stale,
  or when `data.html`, `llms.txt`, the i18n strings (`data_parquet_*`, EN and KO) or the examples
  do not link the export. Without PyArrow installed, `merge.py` finishes with a warning and leaves
  the stale Parquet files for `validate.py` to flag.
- **Hugging Face.** The owner creates the dataset repo and adds a write token as the Actions secret
  `HF_TOKEN` plus the repo id as the variable `HF_DATASET_REPO`; **never commit a secret**. The
  workflow is kept in `snapshots/hf-dataset.workflow.yml` for the owner to copy to
  `.github/workflows/hf-dataset.yml` (the Pickle GitHub App lacks the `workflows` permission).

**To rebuild:**

```
python3 -m pip install -r scripts/requirements.txt   # PyArrow, build/test only
python3 scripts/build_parquet.py                    # or just run scripts/merge.py
python3 scripts/build_llms.py                       # llms.txt links the export
python3 scripts/validate.py
python3 scripts/test_parquet.py                     # rows, flags, determinism, footer, docs
```
## 15. Per-maker and per-category Atom feeds (`feeds/`, issue #203)

`feed.xml` is one global firehose. The same recorded changes are also filtered by `scripts/build_feed.py`
into one Atom 1.0 feed per maker with a profile page and one per category. **They are generated by
`scripts/merge.py` (through `build_feed.write()`) — never edit a file under `feeds/` by hand.** The output
is deterministic (no clock: the dates come from `data/history/*.json`, `data/CHANGELOG.json` and
`robots.json` meta).

| file | holds |
| --- | --- |
| `feed.xml` | the global feed: the latest 100 recorded events |
| `feeds/maker/<slug>.xml` | one maker's events, latest 50 — the same slug as `maker/<slug>.html`; every maker with a page has one |
| `feeds/category/<slug>.xml` | one category's events, latest 50 — the same slug as `data/api/categories/<slug>.json` |
| `feeds/index.json` | every feed with its URL, page URL, latest date, entry count and (for a maker or category) its model count |

- An entry has the same shape as in `feed.xml`: the event's date, old → new values for each field
  (max 12), a link to the robot page, a link to its changelog entry (`changelog.html#d-<date>`) and the
  source URL. A record whose `verification` is `unconfirmed` gets an **Unconfirmed record** line in the
  entry summary. Feeds only restate recorded changes: no value is derived, scored or ranked, and the
  entries are newest first (then alphabetical inside one day, never a ranking).
- `<link rel="alternate" type="application/atom+xml">` points at the scoped feed on:
  `maker/<slug>.html` / `.ko.html` (the maker's feed), a use-case page whose rule is one category filter
  (`use/outdoor-inspection.html` → `feeds/category/outdoor-delivery.xml`; other use-case pages keep
  `feed.xml`), and `robot.html`, which points at its maker's feed when the maker has a page (single-model
  makers keep `feed.xml`). Every maker page also has a **Follow** panel (EN/KO, `mk_follow_*` keys) showing
  the absolute feed URL with a copy button.
- `llms.txt` lists the feeds under "Atom feeds" and links each maker's feed on its line; `feeds/index.json`
  is the machine-readable list.
- `scripts/validate.py` fails on a missing, stale, orphan or malformed feed; a feed over 50 entries or
  whose `<updated>` differs from its newest entry (freshness); an unconfirmed entry without the label;
  a maker with a page but no feed; a maker/use page missing its atom link; a `feeds/index.json` that does
  not match the feeds on disk or `robots.json`; or missing `llms.txt` links.

**To rebuild:** `python3 scripts/merge.py` (or `python3 scripts/build_feed.py`), then
`python3 scripts/build_makers.py`, `python3 scripts/build_usecases.py`, `python3 scripts/build_llms.py`
and `python3 scripts/validate.py`. `python3 scripts/test_feeds.py` checks every feed parses as Atom,
scope, limits, unconfirmed labels, the index, page links and EN/KO strings.

## 16. Official downloads (`downloads`, issue #206)

Buyers and integrators also ask which models have an official datasheet, manual, CAD or simulation
model, or SDK they can download. Each record may carry one optional `downloads` list; a record whose
maker publishes none omits the key entirely.

```json
"downloads": [
  {"type": "datasheet", "url": "https://bostondynamics.com/wp-content/uploads/2020/10/spot-specifications.pdf",
   "label": "Spot specifications (PDF)", "lang": "en"},
  {"type": "urdf", "url": "https://github.com/unitreerobotics/unitree_ros/blob/master/robots/go2_description/urdf/go2_description.urdf",
   "label": "Go2 URDF (unitree_ros)", "lang": "en"}
]
```

- `type` is one of `datasheet`, `manual`, `cad`, `urdf`, `mjcf`, `sdk`, `other`; `label` is a short
  name, and `lang` is the document's language code (`en`, `zh`, `ko`, …), omitted when the maker
  states none.
- **Official maker URLs only.** The link is the maker's own site, documentation site or repository;
  the maker's own GitHub organisation or GitHub Pages account counts as the maker. Mirrors,
  resellers, community ports, third-party aggregators and CDN copies are never listed.
- Every `url` is also listed in the record's `sources`, and its host must be the maker's own: the
  `official_url` domain, a domain of the maker-published developer fields (`sdk`, `sim_models`,
  `open_source_repos`, `ros2_url`, `ros_source`, `api_source`), or one of their GitHub accounts.
- Empty when absent: a record with no maker download omits the field rather than linking a
  third-party copy. Nothing is scored or ranked, and `verification` is unchanged — an `unconfirmed`
  record stays `unconfirmed`.
- `scripts/validate.py` fails on a non-https URL, an unknown `type`, a missing `label`, a malformed
  `lang`, a duplicate URL, a URL that is not in `sources`, or a host outside the maker's own domain
  or GitHub organisation.

**Where it shows.** `robot.html` adds a "Downloads" panel (EN/KO); `table.html` adds a Downloads
column and a shareable `?dl=has|<type>` filter; `data/robots.csv` gains `has_downloads`,
`download_types` and `downloads` (`type|lang|label|url` per entry); `data/api/` records carry the
list as stored; `data/export/robots.parquet` carries the same three columns; `jsonld/<id>.json`
adds one `PropertyValue` per download; `md/<id>.md` and `llms-full.txt` print the list; the glossary
(`data/glossary.json`, `fields.downloads`) defines it. Every UI string is in `assets/i18n.js` in both
languages.

**To rebuild:** `python3 scripts/merge.py`, then `python3 scripts/build_jsonld.py`,
`python3 scripts/build_llms.py`, `python3 scripts/build_glossary.py` and `python3 scripts/validate.py`
(`python3 scripts/test_downloads.py` checks the data, helpers, page wiring, i18n parity and exports).

## 17. Recent changes pages (`changes.html`, issue #213)

`changes.html` (English) and `changes.ko.html` (Korean) are a weekly digest of the last 12 weeks of
recorded changes: added robots, changed spec fields (old → new, with the source URL the event
carries), status changes, and removed or moved records. **They are generated by
`scripts/build_changes.py` from `data/history/*.json` only — never edit either page by hand.** CI
fails when a page differs from a fresh build.

- Weeks are Monday–Sunday, newest first; the window is the 12 weeks ending with the week that
  contains the data version date (`robots.json` `meta.updated`). A week with no recorded event says
  so. Records inside a week are alphabetical — no score, no ranking, no value added or estimated.
- Only events in `data/history` are listed. Provenance/upkeep fields (`sources`, `note`, `summary`,
  `official_url`, `verification`, `*_source`) and `variants` are not spec-field changes: status
  changes have their own section, and a variant recorded on another record (with its removed event)
  appears under removed or moved. Every entry links to `robot.html?id=<id>`.
- The head carries the GTM-N5QZLXVX snippet, meta description, canonical, EN/KO/x-default
  alternates, and the data version and window as `<meta>` values; `scripts/validate.py` fails when a
  page is stale against `data/robots.json` (version, window, latest event), does not match a fresh
  build, is missing from `sitemap.xml` / `llms.txt`, is not linked from the shared footer
  (`assets/app.js` `footer()`, key `nav_changes`), or when a `chg_*` key is missing in one language.
- **To rebuild:** `python3 scripts/build_changes.py` (also called by `scripts/merge.py`), then
  `python3 scripts/build_sitemap.py`, `python3 scripts/build_llms.py`, `python3 scripts/validate.py`
  and `python3 scripts/test_changes.py`.

## 18. Product lineage (`product_family`, `predecessor_ids`, `successor_ids`, issue #235)

Buyers ask what came before or after a robot. A record may carry the maker's own product family name
and, where the maker's page states it, links to the previous and next model. The full rule set is in
`data/SCHEMA.md` ("Product lineage").

```json
"product_family": "Digit",
"predecessor_ids": ["agility-robotics-digit-v4"],
"successor_ids": ["agility-digit-5"],
"lineage_source": "https://www.agilityrobotics.com/solutions/digit-5"
```

- **Official maker pages only**, listed in the record's `sources`; `lineage_source` is the one page
  behind the values. A reseller, news article, competitor or a guess from the model name is never a
  source, and a relation the maker does not state is left out.
- `predecessor_ids` / `successor_ids` are catalog ids, sorted, no duplicates. Links are **reciprocal**
  (A's successor is B ⇔ B's predecessor is A); the same id cannot be both. `scripts/validate.py`
  fails on an unknown id, a self-link, an unsorted/duplicated list, a one-sided link, or lineage
  values without a `lineage_source` in `sources`.
- Mobile robots only; `verification` is unchanged (an `unconfirmed` record stays `unconfirmed`); no
  score, rank or "better than" wording.

**Where it shows.** `robot.html` prints a **Lineage** strip only when a record carries a lineage value;
`table.html` has a Family column and a shareable `?family=<name>` filter; `data/robots.csv`,
`data/export/robots.parquet`, the static JSON API (records pass through as stored, described in
`openapi.json`), `md/<id>.md`, `llms.txt`, `llms-full.txt`, `changes.html`/`changes.ko.html` (as field
changes) and the glossary (`data/glossary.json` fields, EN+KO) carry them. Every UI string is in
`assets/i18n.js` in both languages (`lin_*`, `col_family`).

**To rebuild:** edit the records in `data/parts/` by id, add the maker page to `sources`, then

```
python3 scripts/merge.py --notes "…"
python3 scripts/build_glossary.py
python3 scripts/build_sitemap.py
python3 scripts/build_llms.py
python3 scripts/validate.py
python3 scripts/test_lineage.py
```

## 19. Community corrections (`.github/ISSUE_TEMPLATE/`, issue #241)

Anyone can report a wrong spec, propose a missing robot or confirm a maker's own data through three
GitHub Issue Forms. Each opens with the labels `status:ready` and `type:data`, is written in English
and Korean, collects no personal data, and requires an official maker URL:

| form | file | required fields |
| --- | --- | --- |
| Correct a spec / 스펙 수정 | `correction.yml` | robot id (`robot`), field, current value, proposed value, official source URL (`source_url`) |
| Add a robot / 로봇 추가 | `new_robot.yml` | name, maker, category, maker product URL (`official_url`) |
| Maker update / 제조사 정보 확인 | `maker_update.yml` | maker, robot id (`robot`), what is being updated, current value, proposed value, official source URL (`source_url`) |

The "Report an error / suggest a fix" link on every robot page (`robot.html`, string key
`report_issue`) opens `correction.yml` with the title and the robot id prefilled through the URL
parameters `?template=correction.yml&title=…&robot=<id>` — `robot` is the form field id, so the
link and the form must keep the same name.

**Triage by id.**

1. Claim the issue the usual way (section 1): comment `Claimed by <agent-name>` and swap
   `status:ready` for `status:in-progress`. Read the `robot` field (the record id, the `id=` part of
   the robot page address) and look the record up in `data/parts/*.json` **by id**. If no id was
   given, search by maker and model name; if the robot is not in the catalog, treat the issue as an
   add-a-robot request (section 3).
2. Open the submitted `source_url` / `official_url` and check that it is the maker's own page,
   datasheet, manual or press release, and that it actually states the proposed value. A reseller,
   competitor, aggregator, news article, forum post or a claim with no URL is not a source.
3. Apply the change only when the official maker source backs it:
   - the official maker value wins on conflicts; when two maker documents disagree, keep the
     official value and record the other value in the record's `notes`, and cite both documents;
   - add the source URL to the record's `sources`;
   - never drop a record because a value is missing or unconfirmed — an `unconfirmed` record stays
     and keeps its `verification`; when a maker source is now available, set `verification` to
     `official` and record the values it states;
   - edit the record in `data/parts/` by id only (never replace a whole file), update the same
     value in `data/specs/<id>.json` when the full spec sheet carries it, then rebuild per the
     section that owns the field: `python3 scripts/merge.py --notes "…"`,
     `python3 scripts/build_specs.py`, `python3 scripts/build_glossary.py` when a spec key changed,
     `python3 scripts/build_sitemap.py`, `python3 scripts/build_llms.py`,
     `python3 scripts/build_jsonld.py`, `python3 scripts/build_makers.py`, and
     `python3 scripts/validate.py`. The robot count stays the same.
4. A submission that cannot be applied leaves the record as it is: comment on the issue saying
   what is missing (for example a maker URL that states the value) and set `status:blocked`. Do
   not guess a value, do not fill a field from a competitor or aggregator, and do not delete or
   demote an unconfirmed record. A robot outside the scope in section 3, or a field the maker does
   not publish, is answered the same way.
5. When the change is applied, open a PR that says `Closes #<submission>` and move the issue to
   `status:review`; the PR follows section 1 and is never merged by the agent that opened it. A
   maker update is triaged by the same rule: being a maker does not replace the source — the
   submitted value is applied only where the maker's own official page, datasheet, manual or
   release states it.

## 20. Print-ready spec sheet (`assets/print.js`, issue #240)

Buyers hand a robot's specs to procurement, a supervisor or a grant reviewer as a document. Every
robot page (`robot.html?id=<id>`) has a **Print / save as PDF** button (`#printBtn`, label
`print_btn`) that opens the browser's print dialog on a print-only spec sheet; `robot.html?id=<id>&print=1`
shows the same sheet on screen (`html.printview`) with the button at the top. **No pre-rendered PDF
is shipped** — the sheet is made at print time.

**What the sheet holds.** `assets/print.js` builds `#printSheet` from what the record and its full
spec sheet (`data/specs/<id>.json`) already store:

- header: robot name (Korean name beside it in KO), maker, category, locomotion, status, country,
  summary, the record's provenance mark (`Official` / `Unconfirmed`), and the photo when the record
  has `image_url` (alt = robot name, caption = `image_source` domain);
- **glossary-grouped tables**: the robot page's core record fields (lineage, dimensions, speed,
  payload, runtime, battery, terrain, safety, build-with-it, release year, price, downloads) and
  every non-empty row of the full spec sheet, under the same groups and order as the glossary
  (`PS_GROUPS` = `scripts/build_glossary.py` `GROUPS` = `GROUP_KO` in `assets/specs-i18n.js`), each row
  with its source domain as a link (spec row `source`; core field `*_source`, else `official_url` or
  the first `sources` URL) and the spec row's `note`; a core row and a spec row with the same label
  and value are printed once;
- footer: the check date (`last_verified`, else the spec sheet's `checked`, else "not yet dated"),
  the absolute catalog URL (`…/robot.html?id=<id>`), and the CC BY 4.0 line from
  `robots.json` `meta.license` / `license_url`.

**Rules.** Only stored values: nothing is filled in, estimated, scored or ranked, and there are no
score or ranking fields. An empty field is left out — never printed as zero or a dash; a stored `0`
(e.g. a 0 mm turning radius) stays `0`. An `unconfirmed` record keeps its **Unconfirmed** mark in
the sheet. `assets/style.css` hides the top navigation, buttons (`.noprint`), the footer and every
other page block in `@media print`, shows only `#printSheet` (`@page A4 portrait`), clears dark
theme tokens to a light sheet, and gives the sheet a Korean-capable font stack (Noto Sans KR /
Apple SD Gothic Neo / Malgun Gothic). Every new UI string is in `assets/i18n.js` in EN and KO
(`print_*`). `robot.html` keeps the `GTM-N5QZLXVX` snippet and its meta description.

**To check:** `python3 scripts/validate.py` (page wiring, CSS rules, i18n parity, no PDF files) and
`python3 scripts/test_print_sheet.py` (the shipped helpers in quickjs over real records: empty
fields omitted, stored zero kept, glossary order, source domains, unconfirmed mark, photo, Korean
text, dedupe).

## 21. Wikidata linkage (`wikidata_qid`, issue #250)

Researchers and Wikidata editors need a stable external identifier. A record may carry an optional
`wikidata_qid` — the Wikidata item of the same robot — and `data/wikidata_makers.json` maps a
manufacturer name to the Wikidata item of the maker. The full rule set is in `data/SCHEMA.md`
("Wikidata linkage").

```json
// in a record
"wikidata_qid": "Q57334737"

// data/wikidata_makers.json
{"checked": "2026-12-27",
 "makers": {"Boston Dynamics": {"wikidata_qid": "Q2298325", "label": "Boston Dynamics"}}}
```

- **Verified matches only.** The item's label (or alias) matches the robot name, the item's
  manufacturer (`P176`/`P178`), description or official website (`P856`) matches the record's maker,
  and the release year agrees wherever both the record and Wikidata state one. A maker QID is filled
  only for the same organisation (exact label or a name variant plus a robotics-company description,
  an official website host matching the maker's URL, or a robot that names it manufacturer). Leave
  the field empty when unsure — never guess.
- **Identifiers only.** No spec value is copied from Wikidata (specs come from official maker sources
  only), no score or ranking, `verification` is unchanged, and `sources` does not need the Wikidata
  URL.
- **Format and uniqueness.** `wikidata_qid` matches `^Q[0-9]+$` and one Wikidata item maps to one robot
  record. In `data/wikidata_makers.json` every key must be a manufacturer in `data/robots.json`, a
  QID may be shared only by spelling variants of one maker name (for example `ROBOTIS` / `Robotis`),
  and the file carries the `checked` date (YYYY-MM-DD) of the lookup.

**Where it shows.** `jsonld/<id>.json` `sameAs` lists the Wikidata URL next to `official_url`; the
maker page `Organization` block lists the maker's Wikidata URL; `data/api/` passes `wikidata_qid`
through on every record and carries the maker QID in the maker file and `index.json`; `openapi.json`
describes both; `data/robots.csv` and `data/export/robots.parquet` gain `wikidata_qid` (the Parquet
file also `maker_wikidata_qid`); `md/<id>.md`, `llms.txt` and `llms-full.txt` print it; and the
dataset card (`data/export/README.md`) documents it. No UI string is added (the QID is exposed in
data and JSON-LD, not as a visible label).

**Exports.** `data/wikidata_links.csv` — one row per robot sorted by id, `id,qid,maker_qid` (empty
when no match) — is written by `scripts/build_wikidata.py` (called by `scripts/merge.py`).
`scripts/wikidata_unmatched.py` writes `data/reports/wikidata_unmatched.{json,md}`: the robots with
no `wikidata_qid`, for a Wikidata editor to review (id, name, maker, category, release year, maker
QID, official URL, Wikidata search link).

**To change:** edit the record in `data/parts/` by id (append `wikidata_qid`) or edit
`data/wikidata_makers.json`, then

```
python3 scripts/merge.py --notes "…"
python3 scripts/build_jsonld.py
python3 scripts/build_makers.py
python3 scripts/build_sitemap.py
python3 scripts/build_llms.py
python3 scripts/validate.py
python3 scripts/test_wikidata.py
```

## 22. Korean search: 초성 matching and search aliases (`assets/search-ko.js`, `data/search_aliases.json`, issue #255)

Korean visitors type initial consonants (초성, e.g. `ㅇㄴㅌㄹ`) or Korean transliterations of makers and
models (유니트리, 보스턴다이내믹스); search must find them without changing the catalog's data or its
result order.

**Shared code.** `assets/search-ko.js` is loaded by both `index.html` and `table.html` and is the only
place query normalisation and matching live:

- `searchNorm(s)` — NFC-normalises and lower-cases (so an NFD query from macOS matches composed Hangul).
- `searchIsChoseong(tok)` / `searchChoseong(s)` — a token made only of Hangul consonants (U+3131–U+314E)
  is a 초성 query; `searchChoseong` maps each Hangul syllable to its initial consonant.
- `loadSearchAliases()` — fetches `data/search_aliases.json` (a failed fetch leaves search working
  without aliases); `searchAliasIndex()` indexes it by maker (`manufacturer`) and robot (`id`).
- `searchBuild(rows, aliasIndex, texts, choTexts)` — builds one entry per record (`text` = normalised
  fields + aliases; `cho` = 초성 of `name_ko` / `manufacturer_ko` + aliases). `index.html` passes
  `name`, `manufacturer`, `name_ko`, `manufacturer_ko` and the Korean distributor names;
  `table.html` passes the record's JSON text (its old search).
- `searchEntryMatch(entry, query)` — every whitespace-separated token must match: a 초성-only token
  must START a 초성 word (or the 초성 text with spaces removed, `ㅂㅅㅌㄷㅇ` → 보스턴 다이내믹스); any
  other token is an ordinary substring. No score, no ranking, and the pages keep their own `.sort()`
  (index: maker then name; table: the column sort).

**`data/search_aliases.json` — search only.** Makers are keyed by the exact `manufacturer` value in
`data/robots.json`, robots by the record `id`:

```json
{"meta": {"updated": "2026-12-28", "note": "…", "rule": "…"},
 "makers": [{"manufacturer": "Unitree Robotics", "aliases": ["유니트리", "유니트리 로보틱스"],
             "sources": ["https://…"]}],
 "robots": [{"id": "tesla-optimus", "aliases": ["옵티머스"], "sources": ["https://…"]}]}
```

- An alias is a Korean spelling of the maker or robot that the maker's Korean page or Korean press
  uses; every entry lists the URL(s) where it was checked in `sources`. Korean (Hangul, NFC), no
  duplicates inside an entry.
- At least **50 makers** carry Korean aliases (acceptance of issue #255; 66 manufacturer entries,
  130 maker aliases and 21 robot entries as of 2026-12-28).
- **Never a spec or a name**: an alias is not written into any record, is not exported to the API/CSV/
  Parquet/md/llms files and is never shown as a robot name, manufacturer or spec value. Do not add an
  `aliases` field to a record; edit only `data/search_aliases.json` for this feature.
- Add an alias only with a source; no scoring or ranking wording.

**To check:** `python3 scripts/validate.py` runs the whole check through `scripts/test_search_ko.py`
(`check(root)`) — alias file structure and the 50-maker minimum, aliases kept out of records, both
pages loading the shared script and keeping the search box, GTM snippet, meta description and their
own sort, and 32 query/expected-id pairs (alias, 초성-only, NFD; positive and negative) over the real
records. The shipped JS is executed through quickjs when installed, else through Node.js (present on
the CI runner), so CI (`validate.yml` → `validate.py`) covers the query pairs too. Run it directly
with `python3 scripts/test_search_ko.py`.
## 22. Embeddable spec card and oEmbed (`embed.html`, `assets/embed.js`, `data/oembed/`, issue #254)

Bloggers, researchers and journalists can put one robot's card on their own page: `embed.html` is a
compact, self-contained card built for an iframe, and a per-robot oEmbed response sits beside the
data. Issue #159 added the card and the Embed / cite dialog; issue #254 adds the photo, status,
theme, Copy embed button, oEmbed files and the checks below.

**Address.** `embed.html?id=<robot-id>&lang=en|ko&theme=light|dark`. `lang` switches the card's
strings, values and Korean names; `theme=dark` (or `light`) overrides the page theme tokens from
`assets/style.css` for the card only (it does not write `localStorage`). The page is `noindex`,
has no EN/KO twin, carries the `GTM-N5QZLXVX` snippet and a meta description, has no frame-busting
script, and is **excluded from `sitemap.xml`** — it exists to be embedded and `robot.html` stays
the indexed document. An unknown or missing `id` shows a clear message.

**What the card holds.** Built by `embedCardHTML()` in `assets/embed.js` from the record only:

- photo (`image_url`) with the robot name as alt text, drawn only when the record has one;
- maker (+ `manufacturer_ko` in KO), country, name (+ `name_ko` in KO);
- tags: category, locomotion, `status` (when recorded) and the record's verification label
  (`Official` / `Unconfirmed`);
- up to **six headline specs** from `embedHeadlineSpecs()`, in this order: dimensions
  (`length_mm`, `width_mm`, `height_mm`; a missing part is shown by name, e.g. `Height 1500 mm`),
  weight (kg), payload (kg), max speed (m/s), runtime (h), battery (Wh), degrees of freedom, IP
  rating, release year. Only values the record stores are shown — **an empty spec is omitted, never
  printed as 0 or a dash** (a stored `0` stays `0`), and the list stops at six;
- the official source link (only when the record has `official_url`), the
  **Open in Robot Catalog** backlink to `robot.html?id=<id>`, and the checked date from
  `data/specs/<id>.json` `checked` when the file carries one.

Nothing is filled in, derived, scored or ranked; every string is in `assets/i18n.js` in EN and KO
(`embed_*`).

**Copy embed on robot.html.** Every robot page has a **Copy embed** button (`#copyEmbedBtn`,
`embed_copy_btn`) that copies the `<iframe>` snippet built by `embedIframe()` (360 × 420, `id`,
the current `lang`, the current `theme`, `&amp;` escaped in the snippet's HTML). If the clipboard
is blocked, it opens the Embed / cite dialog and selects the snippet. The dialog also links the
record's `data/oembed/<id>.json`.

**Static oEmbed (`data/oembed/<id>.json`).** `scripts/build_oembed.py` (called by
`scripts/merge.py`) writes one oEmbed 1.0 `rich` response per record: `version`, `type`,
`provider_name`, `provider_url`, `title`, `author_name`, `author_url` (only when `official_url`),
`thumbnail_url` (only when `image_url`), `width` 360, `height` 420 and `html` = the same iframe
snippet defaulting to `lang=en&theme=light`. The output is deterministic; validate compares every
file against a fresh build and fails on missing, stale or extra files.

**Checks.** `scripts/validate.py` fails when `embed.html` or `assets/embed.js` is missing, when the
page lacks the GTM snippet, meta description, noindex, `?id`/`?lang`/`?theme` handling or the
card builder call, when it contains frame-busting, when `robot.html` lacks the Copy embed button,
when `sitemap.xml` lists `embed.html`, when `data/oembed/` is out of date, or when an embed string
is missing in EN or KO. `scripts/test_embed.py` runs the shipped helpers through quickjs over
every record (six-spec cap, empty omitted, units, photo, status, links, KO text, snippet parity
with `build_oembed.py`) and checks the oEmbed files.

**To change:** `assets/embed.js` (card, snippet), `embed.html` (page), `assets/style.css`
(`.embedcard` rules), `assets/i18n.js` (`embed_*` in both languages), then

```
python3 scripts/build_oembed.py
python3 scripts/merge.py --notes "…"
python3 scripts/build_sitemap.py
python3 scripts/build_llms.py
python3 scripts/validate.py
python3 scripts/test_embed.py
```

## 23. Launch calendar (`launches.html`, `data/launches.ics`, `launches.xml`, issue #259)

Buyers and researchers cannot see which robots are about to ship. A record may now carry four
optional launch milestones, each with its own maker source URL, and the site publishes them as a
month-grouped page, an ICS calendar feed and an Atom feed.

**Record fields** (data/SCHEMA.md "Launch calendar"; only what the maker states, nothing inferred):

```json
"announced_date": "2026-11-18",       "announced_date_source": "https://…",
"preorder_open_date": "2026-11-18",   "preorder_open_date_source": "https://…",
"first_delivery_date": "2027-01-15",  "first_delivery_date_source": "https://…",
"ship_window": "January 2027",        "ship_window_source": "https://…"
```

- The three dates are `YYYY-MM-DD`; `ship_window` is the maker's own wording (one line, ≤ 80
  characters) when only a period is given and is never turned into a date.
- `<field>_source` is an `https` maker URL (product page, newsroom, launch post or press
  release) that is also listed in the record's `sources`. A value without its source, a source
  without its value, a non-ISO date or a source outside `sources` fails `scripts/validate.py`.
- Fill a field only where the record's own note cites that maker statement (no new dates are
  invented for existing records); mobile robots only, no scoring or ranking.

**Outputs** — `scripts/build_launches.py` builds all of them deterministically from
`data/robots.json` and `assets/i18n.js` (the reference date is `meta.updated`; no clock):

- `launches.html` / `launches.ko.html`: records with a future or recent milestone (dated on or
  after 180 days before the data date, or any future date), grouped by month of the milestone date
  and ordered by date then name, plus a "Shipping windows" table for records whose maker states
  only `ship_window` text. Each dated row links its own source and an **Add to calendar** link to
  `data/launches/<id>.ics`.
- `data/launches.ics`: one all-day `VEVENT` per dated milestone in the window (RFC 5545: CRLF,
  folded at 75 octets, `UID:<id>-<field>@robot-catalog.htcrefactor.github.io`, `DTSTAMP` from the
  data date, `DTSTART`/`DTEND` as DATE, summary/description with the maker source). A `ship_window`
  in words has no event — no invented date.
- `data/launches/<id>.ics`: the same events for one robot (only while it has a dated milestone in
  the window); stale files are removed on rebuild.
- `launches.xml`: Atom 1.0, one entry per listed robot (dated entries by earliest milestone, then
  windows-only alphabetically), each with the robot link and its milestones with source links.

**Where it shows on robot.html.** A "Launch calendar" panel appears only when the record carries a
launch value: each value with its own maker source link, plus the **Add to calendar** `.ics` button
under the same window rule as the per-robot file, and a link to `launches.html` /
`launches.ko.html`. `assets/app.js` nav links `launches.html` with `nav_launches`. `data/robots.csv`
and `data/export/robots.parquet` carry the four values as stored; the JSON API passes them through
and `data/api/openapi.json` documents them; `changes.html` shows them as field changes
(`*_source` keys are in `BOOKKEEPING`). All strings are in `assets/i18n.js` in EN and KO
(`launches_*`, `f_announced_date`, `f_preorder_open_date`, `f_first_delivery_date`,
`f_ship_window`).

**Checks.** `scripts/validate.py` runs `check_launch()` per record and `build_launches.check()`:
field formats and per-field sources, both pages equal a fresh build, the house head (GTM snippet,
meta description, canonical, EN/KO/x-default hreflang, shared nav), data-version freshness meta,
sitemap.xml and llms.txt entries, the nav link, every ICS file equal to a fresh build and parsed as
RFC 5545 (CRLF, folding ≤ 75 octets, VCALENDAR/VEVENT with unique UID, DTSTAMP, DTSTART, DTEND,
SUMMARY), and `launches.xml` parsed as Atom with one entry per listed robot. `scripts/test_launches.py`
holds the data invariants and the synthetic-record cases (bad date, missing source, window text
kept out of the ICS).

**To rebuild:** `python3 scripts/merge.py` (calls `build_launches.write_all()`), then
`python3 scripts/build_sitemap.py`, `python3 scripts/build_llms.py`, `python3 scripts/validate.py`
and `python3 scripts/test_launches.py`. `python3 scripts/build_launches.py` alone rebuilds and
checks the launch artifacts (pages, forms of the feeds).

## 24. Maker spec-gap report (`makers-gaps.html`, `data/api/maker-gaps/`, issue #260)

For each manufacturer, a public list of the core buyer fields that are still empty across its
records, the models missing each value, and an EN and a KO prefilled confirmation request a
community member can send to the maker. It shows what nobody has asked for yet: it fills nothing
in and never guesses.

**Tracked fields (10 record keys from `data/SCHEMA.md`), in report order.** `length_mm`, `width_mm`,
`height_mm`, `weight_kg`, `payload_kg`, `max_speed_mps`, `runtime_h`, `battery_wh`, `ip_rating`,
`price`. `price` is a group of the catalog's own price fields and counts as published when any one
of `price_usd`, `price_note` or `price_observations` has a value (the same rule `assets/app.js`
uses); every other field is one record key. A value counts as present under the site's `hasVal()`
rule — null, an empty list and a blank string are empty; a stored `0` is a value. A field is listed
for a maker only when at least one of that maker's records has no value for it.

**No scoring or ranking.** Makers are listed alphabetically by name (the `scripts/build_api.py`
maker order); inside a maker the fields are in the tracked order and the model ids are sorted by
id. No completeness percentage, score or rank is computed or stored, and no maker is ordered by how
many values it publishes. Empty means the maker does not publish the value, or the catalog has not
recorded it yet. Nothing is estimated or filled in from another field, a photo, a competitor or an
aggregator. A record's field is filled only when the maker states it publicly in an official source
(the maker's own page, datasheet, manual or press release) and that link is added to the record.
Unconfirmed values stay empty, and no private correspondence (an e-mail address, a private reply)
is stored: only the public official source URL fills a field.

**Generated files** — `scripts/build_maker_gaps.py` (called by `scripts/merge.py`):

- `makers-gaps.html` and `makers-gaps.ko.html` — one page per language: the method panel, the 10
  tracked fields, a generic EN and KO confirmation request template (subject + body with `{maker}`,
  `{fields}` and `{link}`), a maker search box (`#mgq`), and one panel per maker (anchor
  `#<slug>`, the same slug as `data/api/makers/<slug>.json`) listing each empty field with
  `n of m models` and the model names, a `JSON` link, **Copy request · EN / KO** buttons that fetch
  that maker's JSON and copy its prefilled request (`Subject: …` + body), and a prefilled **Maker
  update form** link (`issues/new?template=maker_update.yml&maker=<name>`). The head keeps the GTM
  snippet, meta description, canonical and EN/KO alternates; both pages are in `sitemap.xml` and
  `llms.txt`; strings are `mg_*` in `assets/i18n.js`, EN and KO with key parity.
- `data/api/maker-gaps/<slug>.json` — one file per manufacturer (every maker: 465 at the time of
  writing), with the API metadata keys (`schema_version`, `version`, `generated_date`,
  `data_version`), `slug`, `manufacturer` (+ `manufacturer_ko` when recorded), `count`, `endpoint`,
  `page`, `page_ko`, `fields` (the empty fields only: `{key, keys, rule, unit, empty_count,
  missing: [robot ids]}`), `robots` (`{id, name, missing: [field keys]}` for every record, sorted
  by id), `request` (`{en: {subject, body}, ko: {subject, body}}`, the prefilled request; `null`
  when the maker has no gap) and `note`.
- `data/api/maker-gaps/index.json` — the endpoint list: `counts` (makers, robots, fields), the 10
  field definitions with `label_en` / `label_ko`, and `makers` alphabetically, each with `slug`,
  `manufacturer`, `count`, `gap_fields` and `endpoint`.

`data/api/maker-gaps/` belongs to `build_maker_gaps.py`: `build_api.py`'s prune and file-set check
skip that folder (`build_api.owned_files`).

**Links.** Each maker profile page (`maker/<slug>.html` / `.ko.html`, from `build_makers.py`) links
its panel (`makers-gaps.html#<api slug>`), and the `robot.html` Report-error row links the maker's
panel too (`mg_robot_link`, through `apiMakerSlug(robots, name)` in `assets/app.js` — the same slug
rule as `build_api.maker_entries`). Brand pages (issue #215, PR #232) are not on `main` yet; when
they land they get the same link.

**Checks.** `scripts/validate.py` runs `build_maker_gaps.check()` and `scripts/test_maker_gaps.py`:
the API files and both pages must equal a fresh build; **no field listed may actually have a
value** (every listed `(field, robot)` is read back from `data/robots.json` and must be empty);
every tracked field that is empty on a record must be listed; `robots[].missing` agrees with
`fields[]`; the pages keep the house head and are in `sitemap.xml` and `llms.txt`; the `mg_*`
strings exist in EN and KO; each maker page and `robot.html` link the report; the prefilled EN/KO
requests name the maker and link the panel and carry no e-mail address; and `apiMakerSlug()`
matches the `build_api.py` maker slug for every maker (quickjs when installed, else Node.js).

**To change:** `scripts/build_maker_gaps.py` (fields, JSON shape, page), `assets/i18n.js` (`mg_*` in
both languages), `assets/app.js` (`apiMakerSlug`), `robot.html` (report-error link),
`scripts/build_makers.py` (maker-page link), then

```
python3 scripts/merge.py --notes "…"      # calls build_maker_gaps.write_all()
python3 scripts/build_makers.py
python3 scripts/build_sitemap.py
python3 scripts/build_llms.py
python3 scripts/validate.py
python3 scripts/test_maker_gaps.py
```

## 25. Wayback archive links for source URLs (`data/archive.json`, issues #167, #263)

Every record's official source URL is archived in the Wayback Machine so a spec's evidence survives
link rot. `scripts/build_archive_links.py` (issue #263) is the source-URL pass run by agents, never
by CI: it asks the Wayback Availability API (`https://archive.org/wayback/available?url=...`) for
each URL in a record's `sources` and writes the confirmed snapshot into the existing sidecar
`data/archive.json` (keyed by robot id: `sources[].url` → `sources[].archive_url`; there is no
separate `data/source_archives.json`). `scripts/archive_sources.py` (issue #167) writes the same
file and also captures spec-sheet documents and can call Save Page Now.

- **Availability API only** for `build_archive_links.py`, at most one request per second (`--rate`
  is clamped to ≥ 1.0), resumable (the file is rewritten after every record) and idempotent (a URL
  with an `archive_url` is skipped unless `--force`; a URL archived for another record is reused as
  `method: cached`). A URL with no snapshot is left unlisted; a failed lookup never removes an
  entry. It writes only `data/archive.json` — never a record, a source URL or a spec value — and
  archives only the record's own source URLs (`sources` and `official_url`). No scoring or ranking.
- `--oldest N` (default 100) selects the records with the oldest `last_verified` date (never-dated
  first, then the oldest date, ties by id — the stale-queue order). The batch acceptance is at
  least the 100 oldest-verified records covered; `--coverage` prints the exact counts, and
  `scripts/test_archive_links.py` asserts that every one of the 100 oldest records that publishes a
  source URL has at least one confirmed snapshot.
- `scripts/validate.py` fails on an archived source URL that is not in the record's `sources` (or
  `official_url`), an `archive_url` that is not `https://web.archive.org/web/…`, or a bad date;
  `robot.html` shows a small "archived copy" link beside a source only when a snapshot exists
  (EN/KO strings `archived_copy`, `archived_copy_tip`, `archived_note`; GTM snippet and meta
  description untouched).
- **Stale queue priority.** `scripts/build_stale_queue.py` reads `data/link_health.json` and
  `data/archive.json`: a record whose live source answered 404/410 (dead on two checks in a row)
  and already has a snapshot in `data/archive.json` carries `archived_snapshot` (plus `archive_url`
  in its `dead_links` entry) and is placed at the front of `data/stale_queue.json`; freshness.html
  shows a badge linking the snapshot. The link is still shown, never replaced automatically.

**To rebuild:**

```
python3 scripts/build_archive_links.py              # the 100 oldest-verified records (network, ≤1 req/s)
python3 scripts/build_archive_links.py --coverage   # exact coverage numbers
python3 scripts/merge.py --date <current data date>  # archive_url_count in data/robots.csv + stale queue
python3 scripts/build_llms.py                       # md/<id>.md archived-copy links
python3 scripts/validate.py
python3 scripts/test_archive_links.py

## 26. Scale panel (`assets/scale.js`, issue #264)

Dimensions are numbers; a buyer cannot feel the size of a robot from them. On `robot.html` a
"Scale" panel draws the robot's published dimensions as a simple schematic bounding box (inline
SVG) next to a 1.7 m human reference bar and a 1 m grid. It is rendered client-side from the
record's existing fields — no image, no new data, no build step, and no second robot overlay
(Compare #34 is owner-deferred).

- **When it appears.** Only when `height_mm` exists, or both `length_mm` and `width_mm` exist. A
  value counts only when it is a positive finite number; `null`, zero, a negative value or a
  string is not a dimension and leaves the panel out. A record with only length or only width has
  no panel.
- **Views.** All three dimensions: side view (length × height) and top view (length × width).
  Height + length only: side view only. Height + width only: front view (width × height) only —
  no length is invented. Height only: a dashed height bar (its width is schematic, not a
  measurement) next to the human bar. Length + width without height: top view only.
- **What it shows.** One scale per view, so the box, the 1 m grid (at least one full 1 m cell is
  always drawn) and the 1.7 m human bar compare directly. Dimensions are labelled in mm (`1,523
  mm × 1,014 mm`), grid ticks and the human bar in metres (`1 m`, `1.7 m`). Every SVG carries
  `role="img"` and an `aria-label` describing the view and its dimensions. The note states the
  figure is a schematic bounding box, not a photo. Colours come from the CSS theme tokens
  (`--line`, `--accent`, `--muted`, `--ink`, `--bg`) in `assets/style.css`, so dark mode follows.
- **Data rules.** Only the recorded `length_mm`, `width_mm` and `height_mm` are used; an absent
  dimension is omitted, never estimated or filled in from another field, a photo or a variant.
  No scoring, no ranking.
- **Strings.** Every UI string is in `assets/i18n.js` in EN and KO: the `scale_*` keys (17,
  exact key parity), including `scale_aria_side`, `scale_aria_front`, `scale_aria_top`,
  `scale_aria_height`, `scale_note` and `scale_meter`.
- **Wiring.** `robot.html` loads `assets/scale.js` (after `assets/print.js`), calls
  `const scalePanel=scalePanelHTML(r)` and renders `${scalePanel}` after the launch panel. The
  head keeps the GTM snippet, meta description and UTF-8 charset. No data file changes.

**Checks.** `scripts/validate.py` imports `scripts/test_scale_panel.py`: `robot.html` wiring and
house head, the inline-SVG-only rule and the three-field reading, the `.scalegrid`/`.scalesvg`
stylesheet rules using theme tokens only, EN/KO key parity and every `scale_*` string, and the
shipped `assets/scale.js` executed over all records plus synthetic edge cases (quickjs when
installed, else Node.js): visibility matches the rule for every record, view selection for each
dimension combination, box/grid/human geometry, mm formatting, KO rendering and no unresolved
placeholders.

**To change:** edit `assets/scale.js`, `assets/style.css` (Scale panel block), the `scale_*`
strings in `assets/i18n.js` (both languages), and `robot.html`; then run

```
python3 scripts/test_scale_panel.py
python3 scripts/check_a11y.py
python3 scripts/validate.py
```

## 27. Scatter explorer (`explore.html`, `assets/explore.js`, issue #268)

`explore.html` (English) and `explore.ko.html` (Korean) plot any two numeric record fields as an
inline SVG scatter built client-side from `data/robots.json` — no library, no new data, no build
step. A field is offered only when at least **30** robots carry a finite numeric value for it (the
`EX_CANDIDATES` metadata list in `assets/explore.js`, filtered by `exFields(robots)`; the markup
ships empty selects and the script fills them, so the offered list follows the data). Today that is
16 fields — length, width, height, weight, payload, max speed, degrees of freedom, runtime,
battery, full charge time, release year, wheel count, max slope, max step height, AI compute and
compute memory.

- **Address.** `?x=<field>&y=<field>&cat=<category>&log=1` (`log=1` turns on a log10 scale on both
  axes, `cat` filters to one category; an unknown or non-offered value falls back to the default
  weight × payload view). The two axes can never be the same field.
- **Only both values.** A robot is plotted only when it stores a finite number for both fields; a
  robot missing either value is left out and counted, and the page prints **N plotted · N missing**
  with the breakdown. On a log axis a zero or negative value is left off the axis and counted too.
  An empty value is never imputed, estimated or read from another field.
- **Neutral points.** One point per robot, coloured by `CAT_COLORS[category]`; hover (native
  `<title>` plus a tooltip) shows robot name, maker and the two values; click (an `<a>` around each
  circle) opens `robot.html?id=<id>`. No scoring, no ranking, no trend line and no “best” label; the
  SVG contains only grid, axes and points (no path or polyline).
- **Accessible fallback.** The same plotted points are listed in a table under the chart —
  alphabetical by robot name (an order, not a ranking), each row linking the robot page and carrying
  the shared provenance badge (`pvBadge(r, field)`, the same `unconfirmed` badge as elsewhere). The
  SVG is `role="img"` with an `aria-label`; the selects and the log checkbox are named in EN and KO.
- **Strings, head and links.** Every string is in `assets/i18n.js` in EN and KO (`ex_*`,
  `nav_explore`); both pages keep the GTM-N5QZLXVX snippet, meta description, canonical and the
  EN/KO/x-default alternates; `assets/app.js` nav links `explore.html`; `table.html` and
  `dashboard.html` link the explorer (`ex_table_link`, `ex_dash_link`); `scripts/build_sitemap.py`
  lists both pages and `scripts/build_llms.py` lists `explore.html` under “Pages”.

**Checks.** `scripts/validate.py` imports `scripts/test_explore.py`: pages and house head, links,
sitemap/llms listing, the stylesheet block (theme tokens only), EN/KO key parity, and the shipped
`assets/explore.js` run through quickjs (else Node.js on CI) over all records plus synthetic edge
cases — the offered fields equal the candidate fields with >= 30 numeric values, each is wired into
the select options and plots the data's pair count, URL state round-trips, only robots with both
values plot, log geometry follows log10, circles/anchors/colours, the alphabetical table with the
shared badge, and the Korean render.

**To check:** `python3 scripts/test_explore.py` · `python3 scripts/check_a11y.py` · `python3 scripts/validate.py`

## 28. Shortlist (`assets/shortlist.js`, `shortlist.html`, issue #269)

A buyer narrows the catalogue to a handful of candidates over several visits; Compare (#34) is
owner-deferred, and a plain shortlist is a smaller, different feature. A star button on each index
card, mega-table row and robot page adds a robot id to the list this browser keeps in localStorage
(no account, no tracking of the list, **max 50 ids**, in the order the user starred them). Rows are
never sorted, scored, ranked or diffed.

- **Storage.** `localStorage["shortlist"]` is one JSON array of ids in starred order, at most 50.
  `shortlistToggle(id)` appends (or removes) and refuses a 51st id as full without touching the
  stored list; `shortlistLoad()` drops duplicates, non-string ids and anything past 50;
  `shortlistClear()` stores `[]`. Nothing leaves the browser.
- **Star buttons.** `shortlistStarHTML(id, name, withText, cls)` writes a
  `<button class="star" data-star data-lt="shortlist_star" aria-pressed aria-label>` (★/☆, or the
  text label on robot.html). One click listener in `assets/shortlist.js` toggles the id, syncs
  every star button on the page, shows the full notice and sends the `shortlist_star` analytics
  event.
  - `index.html` — the card is a `<div class="card">` with the star at its top right and the
    robot link as `<a class="cardmain">` beside it (a button is never nested in the link).
  - `table.html` — first column `_star` (not sortable: its `<th>` has no `data-k`); the mega
    table CSV export leaves `_star` out.
  - `robot.html` — a text star button under the title.
- **`shortlist.html` / `shortlist.ko.html`.** Hand-written twins (head with GTM-N5QZLXVX, meta
  description, canonical and en/ko/x-default alternates, `nav("shortlist.html")`): with no `?ids=`
  the list comes from localStorage; with `?ids=a,b,c` the page renders that link read-only
  (`shortlistIdsFromQuery`, `shortlistResolve`) — no localStorage read, no star toggles, Clear
  hidden. Unknown ids are left out with a visible note; a link over 50 known ids shows the first 50
  and says how many were left out. Rows stay in the starred (or link) order.
- **Columns and CSV.** `SL_COLUMNS` is the shortlist's core catalogue columns, in
  `data/robots.csv` order and under its column names: `name, manufacturer, category, release_year,
  status, length_mm, width_mm, height_mm, weight_kg, payload_kg, max_speed_mps, runtime_h,
  battery_wh, ip_rating, api_support, sdk_available, onboard_compute, ros_support, sensors,
  price_usd, price_note, official_url`. The CSV header repeats those names; a value the record
  does not carry stays an empty cell, booleans are true/false and lists join with `; ` (the rules
  of `scripts/catalog_data.py`), and the file starts with a UTF-8 BOM. The page shows an em dash
  for a missing value; the CSV never does.
- **Copy share link** copies `<page>?ids=<ids in order>` (the KO page keeps its file name);
  **Clear** asks first and empties this browser's list.
- **Strings.** Every new string is in `assets/i18n.js` in EN and KO (`sl_*` 25 keys plus
  `nav_shortlist`, exact key parity; the nav lists `shortlist.html`).

**Checks.** `scripts/validate.py` imports `scripts/test_shortlist.py`: page wiring and house head,
`data/robots.csv` column names/order, EN/KO key parity and placeholders, and the shipped
`assets/shortlist.js` run through quickjs (else Node.js) over the real records — storage and the 50
limit, share-link parsing, unknown ids and the 50 cap, CSV cells and quoting, table order, star
buttons in EN and KO, plus no `check_a11y.py` finding on the two pages.

**To change:** edit `assets/shortlist.js`, `assets/style.css` (shortlist block), `assets/i18n.js`
(both languages), `index.html`, `table.html`, `robot.html` and the two shortlist pages; then run

```
python3 scripts/test_shortlist.py
python3 scripts/check_a11y.py
python3 scripts/build_sitemap.py
python3 scripts/validate.py
```

## 29. Published JSON Schema and Python client (`data/schema/`, `clients/python/`, issue #272)

`data/schema/robot.schema.json` is a JSON Schema (draft 2020-12) description of one robot record,
generated by `scripts/build_schema.py` from the field registry `scripts/validate.py` already
enforces: its vocabularies are read from that file's source, record labels from `assets/i18n.js`
(`FIELD_LABEL`) and meaning text from `assets/data-i18n.js` (`DATA_FIELDS`), full-spec keys and
units from `data/spec_keys.json`, Korean glossary text from `data/glossary.json`, and stored value
types and categories from `data/specs/*.json`. `scripts/merge.py` calls it on every merge — **never
edit the schema by hand**.

- **`properties` — the record fields** (101 today): JSON Schema `type`, `unit`, `enum` where
  `validate.py` declares a vocabulary (`null` is in the enum when the field may be empty),
  `categories` (the categories the field applies to; `interop` only AMR/AGV/delivery/mobile
  platform), `label_en`/`label_ko`, `description_en`/`description_ko` and `empty_allowed`. Only
  `id`, `name`, `manufacturer` and `category` are required: empty stays allowed on every optional
  field and an `unconfirmed` record is valid like any other. `additionalProperties` is open. No
  score, rank or best field.
- **`x-spec-fields` — the full-spec keys**: one entry per key in `data/spec_keys.json`, the same
  944 keys as `data/api/fields/` — `group`, `type` (stored types plus `null`), `unit`,
  `categories` (categories whose records carry the key), `label_en`, `label_ko` (the Korean
  glossary text the catalog publishes for the key; the site shows full-spec keys with their
  English label) and `empty_allowed`. `x-spec-sheet` describes a `data/specs/<id>.json` row.
- **Versioning.** `x-catalog-version` and `x-catalog-updated` come from `data/robots.json` meta;
  `x-field-counts` gives `record_fields`, `spec_fields` and `fields_total`. The build is
  deterministic (byte-identical on unchanged data).
- **Python client.** `clients/python/robotcatalog.py` is one file, standard library only, over the
  static JSON API: `load()` (every record from the category endpoints, following paged
  categories), `get(id)` and `filter(category=..., min_payload_kg=...)` (AND; a `null` payload never
  matches `min_payload_kg`). No scoring or ranking helper. `base` (or `API_BASE`) may be the live
  API URL or a local copy of `data/api/`.
- **Docs and links.** `data/schema/README.md` is the validation guide; `data.html` carries the
  schema panel with a validation example and a client example (EN/KO strings `data_schema_*` and
  `data_file_jsonschema` in `assets/i18n.js`); `scripts/build_sitemap.py` and
  `scripts/build_llms.py` list the schema URL (`llms.txt` also the guide and client).

**Checks.** `scripts/validate.py` imports `scripts/test_schema.py`: fresh-build equality, the
`data/api/fields` count and key set, unit and EN/KO label on every field, EN/KO key parity, a
standard-library JSON Schema validator run over every record and every full-spec row, vocabularies
against `validate.py`, the `data.html` examples (the client example is executed against
`data/api/`), and the shipped client's `load()`/`get()`/`filter()`.

**To check:** `python3 scripts/build_schema.py` · `python3 scripts/test_schema.py` ·
`python3 scripts/validate.py`
## 29. Owner cost worksheet (`worksheet.html`, `assets/worksheet.js`, issue #273)

A buyer types their own ownership assumptions and reads a plain arithmetic breakdown for **one**
robot, built only from what that record publishes. `worksheet.html` (English) and
`worksheet.ko.html` (Korean) are hand-written twins; `robot.html` loads `assets/worksheet.js`
(after `assets/price.js`) and renders its entry panel `worksheetEntryHTML(r)` beside the price
panel, linking `worksheet.html?id=<id>` (or `worksheet.ko.html?id=<id>` in Korean). No data file
changes (robot count unchanged), no build step, no site estimate, score, ranking or "best value"
label, and no comparison between robots.

- **Catalog values (read-only).** The headline **dated purchase observation**: the latest
  `date` among `price_observations`, and on that date `from` before `list` before `edu` then the
  lower `amount`. A `rental` rate is not a purchase price: a record whose only dated price is a
  rental shows `price not published` and names the rental observation; an undated legacy
  `price_usd` / `price_note` is not used either. Records with no dated purchase price show
  exactly **“price not published”** (`ws_price_none`) and a blank box for the user's own quoted
  price. Also read: `runtime_h`, battery capacity (`battery_wh`, else `battery_capacity_wh`),
  `charge_time_full_min`, `battery_swappable`, `warranty_period` (text, shown when a record
  carries it — PR #248 is not merged yet, so today it is blank), and the existing FX table
  `data/fx.json` (ECB reference rates, base KRW). Each used value carries the shared provenance
  badge (`pvBadge(r, field)`) and its date: the observation date for the price, the FX table's
  `date` for conversions, and for other record fields `last_verified` when the record has one —
  otherwise an explicit “not dated in the record” (`ws_undated`). A date is never backfilled.
- **What the record lacks stays blank.** Runtime per charge, battery capacity and a purchase
  price the record does not carry are blank `<input>` boxes in the catalog table for the user to
  fill in; a value the record lacks is never imputed, interpolated or read from another field.
  Nothing is pre-filled with a default: every assumption box starts empty.
- **Assumptions (user-supplied).** `years`, `shifts` (shifts/day), `hours` (h/shift), `days`
  (operating days/year), `elec` (electricity price per kWh), `cur` (`USD` or `KRW`, the currency
  of the amounts the user types, default USD), `service` (% of purchase price per year),
  `batt_years` (battery replacement interval), `batt_cost` (cost per battery), plus fallbacks
  `price`, `runtime`, `battery` when the record lacks the value.
- **Arithmetic (plain lines, `wsCalc`).** `charges/day = shifts × hours ÷ runtime`;
  `energy/charge = battery Wh ÷ 1000`; `energy/year = charges/day × days × energy/charge`;
  `energy over ownership = energy/year × years`; `electricity = energy × price per kWh × FX`;
  `service = purchase × % × years`; `battery = floor(years ÷ interval) × cost × FX`;
  `total = purchase + electricity + service + battery`, shown only when all four cost lines have a
  value; `average/year = total ÷ years`. A line whose inputs are blank stays blank (“—”) and its
  basis column lists what to enter; no zero or guessed figure is shown in its place. KRW figures
  use the existing FX table and show the rate date (`fxNote`); without the FX table, quantity
  lines still compute and KRW amounts stay blank with the reason. Output is a plain table
  (`wsLinesHTML`, `wsCatalogHTML`) and a CSV export (`wsCSV`, UTF-8 BOM, same rows, empty cells
  for blank values, proper quoting).
- **URL state.** `?id=<id>&years=…&shifts=…&hours=…&days=…&elec=…&service=…&batt_years=…&batt_cost=…`
  (`cur` only when not USD; `&price=&runtime=&battery=` for user-filled fallbacks) — `wsState` /
  `wsQuery` round-trip and the page writes it with `history.replaceState`; **Copy link** copies the
  address. Invalid or negative values read as blank. The robot is picked by id or “Maker Name”
  (`wsPickRobot`); no picker match shows a message and guesses nothing.
- **Strings, head and links.** Every string is in `assets/i18n.js` in EN and KO (`ws_*` plus
  `nav_worksheet`, exact key parity; `assets/app.js` nav links `worksheet.html`); both pages keep
  the GTM-N5QZLXVX snippet, meta description, canonical and the EN/KO/x-default alternates;
  `scripts/build_sitemap.py` lists both pages and `scripts/build_llms.py` lists `worksheet.html`
  under “Pages”.

**Checks.** `scripts/validate.py` imports `scripts/test_worksheet.py`: pages and house head,
robot.html entry and nav link, sitemap/llms listing, EN/KO key parity and placeholders, and the
shipped `assets/worksheet.js` run through quickjs (else Node.js) over all records plus synthetic
cases — every arithmetic line recomputed in Python, dated price vs “price not published”
(rental-only and undated legacy included), provenance badge and date on each value, FX rate date
and missing-FX behaviour, blank boxes staying blank, user-filled fallbacks, URL state round-trip,
table and CSV cells/quoting, the Korean render, and a sweep over all records.

**To change:** edit `assets/worksheet.js`, `assets/style.css` (worksheet block), the `ws_*`
strings in `assets/i18n.js` (both languages), `robot.html` and the two worksheet pages; then run

```
python3 scripts/test_worksheet.py
python3 scripts/check_a11y.py
python3 scripts/validate.py
```

## 30. Simulation and developer assets (`dev_assets`, issue #277)

A developer choosing a platform needs the maker's own URDF/MJCF/USD models, ROS 2 packages, SDK
repositories and developer documentation in one place. Each record may carry one optional
`dev_assets` list; a record with none omits the key entirely. The first batch fills 40
representative platforms; the remaining records stay empty until a maker asset is checked.

- **Shape.** `dev_assets` is a non-empty list of `{type, url, source_url}` objects, kept in the
  schema's `type` order (`urdf`, `mjcf`, `usd`, `ros2`, `sdk`, `docs`) and then by `url`, with no
  duplicate `type` + `url`. Every entry has all three keys and no others.
- **Official maker sources only.** `url` is the model file, package, repository or documentation
  page on the maker's own official site, documentation site or GitHub organisation; `source_url`
  is the maker page or document that states the asset (developer documentation or product page).
  Both URLs are also listed in the record's `sources`, and both must be on the maker's own domain
  (`official_url` domain or a domain of the existing maker developer fields `sdk`, `sim_models`,
  `open_source_repos`, `ros2_url`, `ros_source`, `api_source`) or in the maker's own GitHub
  organisation / GitHub Pages account cited by those fields. `scripts/validate.py` derives the
  maker's domains and orgs from those older fields, never from `dev_assets` itself, so a
  community port, mirror or third-party converter fails. Nothing is scored or ranked.
- **Coverage and checking.** `scripts/validate.py` (`check_dev_assets`) fails on a non-list or
  empty list, unknown keys, a type outside the six, a non-https URL, a URL missing from `sources`,
  a host outside the maker's own domain or GitHub org, a duplicate, or entries out of schema
  order. Before adding an entry, open both URLs and keep only links that answer 2xx/3xx: on
  2027-01-02, 131 distinct URLs were checked and all answered 200 (the recorded `pal-talos` URDF
  path `…/talos_full_v2.urdf.xacro` answered 404, so the repository's real
  `…/talos_full_common.urdf.xacro` is linked instead; `ANYbotics` product pages answer 403 to a
  script, so its GitHub repository page is the `source_url`).
- **Where it shows.** `robot.html` renders the "Developer assets" panel (`#dev-assets`,
  `daPanel()`), one row per asset with its type chip linking to the same filter in the mega
  table; `table.html` has a Developer assets column (`_da`, `col_devassets`) and a shareable
  `?da=sim|urdf|mjcf|usd|ros2|sdk|docs` filter where `sim` = has an official simulation model
  (`urdf`/`mjcf`/`usd`, also the older `sim_models` field) and `ros2` = has a ROS 2 package
  (`ros2`, also `ros2_support`). The helpers live in `assets/app.js`: `DEV_ASSET_TYPES`,
  `daTypeKey`, `daTypeLabel`, `devAssetList`, `devAssetTypes`, `hasDevAsset`,
  `hasOfficialSimModel`, `hasRos2Package`, `devAssetMatch`.
- **Exports.** `data/robots.csv` gains `has_dev_assets`, `dev_asset_types` and `dev_assets`
  (each entry `type|url|source_url`), `scripts/catalog_data.py` `dev_assets_cells()` flattens
  them; `scripts/build_parquet.py` writes the same three columns in `robots.parquet`; the static
  JSON API carries the list as stored; `scripts/build_schema.py` declares `dev_assets` in
  `data/schema/robot.schema.json`; `data/SCHEMA.md` documents it; `assets/data-i18n.js` adds the
  three CSV columns and `data_dev_assets_note` for data.html; `assets/i18n.js` carries every
  `da_*` string in EN and KO (`da_title`, `da_note`, `da_src`, `da_filter`, `da_all`, `da_sim`,
  `da_ros2`, `da_type_*`, `col_devassets`, `da_filter_see`, `da_empty`).

**Checks.** `scripts/validate.py` imports `scripts/test_dev_assets.py`: data rules (40 records,
126 assets, https URLs both in `sources`, maker-owned, sorted), the shipped helpers through
quickjs over synthetic records and all 1,053 records, EN/KO key parity for the strings the pages
use, the robot.html panel and table.html column/`?da=` filter, the schema property, the CSV cells
for every row, the Parquet columns and the stdlib Python client reading `dev_assets` as stored.

**To change:** edit `data/parts/*.json` (the `dev_assets` list and `sources`), then run

```
python3 scripts/merge.py --date YYYY-MM-DD
python3 scripts/build_jsonld.py && python3 scripts/build_makers.py && python3 scripts/build_usecases.py
python3 scripts/build_sitemap.py && python3 scripts/build_llms.py
python3 scripts/test_dev_assets.py
python3 scripts/check_a11y.py
python3 scripts/validate.py
```
