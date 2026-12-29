---
license: cc-by-4.0
pretty_name: Robot Catalog — mobile robot specifications
language:
  - en
  - ko
tags:
  - robotics
  - mobile-robots
  - amr
  - agv
  - humanoid
  - quadruped
  - robot-specifications
  - dataset
  - tabular
  - parquet
size_categories:
  - 1K<n<10K
configs:
  - config_name: robots
    data_files:
      - split: train
        path: robots.parquet
  - config_name: robot_specs
    data_files:
      - split: train
        path: robot_specs.parquet
---

# Robot Catalog — mobile robot specifications

An open catalog of **1,016 mobile robots from 459 makers in 9 categories** — humanoids, quadrupeds,
AMRs, AGVs, wheel-legged robots, indoor and outdoor delivery robots, mobile platforms and the Misc
records kept from competitor listings. Every value comes from the manufacturer's own page,
datasheet, manual, press release or lab paper; a value the maker does not publish is empty (null)
rather than estimated. There is **no scoring, no rating and no ranking**.

This folder is the Hugging Face dataset source: two Apache Parquet files built from the catalog,
this dataset card, and the schema behind them. Homepage and full documentation:
<https://htcrefactor.github.io/robot-catalog/data.html>. Repository:
<https://github.com/htcrefactor/robot-catalog>.

Counts below describe the `2026.12.20` build. Each Parquet file also carries the live values in its
key-value metadata: `robot_catalog_version` (catalog snapshot), `robot_catalog_updated`,
`robot_catalog_count` (robots), `robot_catalog_spec_rows` (long-form rows) and
`robot_catalog_export_hash`.

## Files

| file | rows | what it holds |
| --- | --- | --- |
| `robots.parquet` | 1,046 | One row per robot, sorted by `id`, with 72 core columns. Same count as `data/robots.json`. |
| `robot_specs.parquet` | 7,216 (218 robots) | Long-form full-spec-sheet rows: `robot_id`, `key`, `value`, `unit`, `source_url`, `official` and companions. |

### `robots.parquet` — core columns

One row per robot. An absent value is null (never a placeholder string or zero). List columns are
Parquet `list<string>`; an empty list is null.

| group | columns (type) |
| --- | --- |
| Identity | `id`, `name`, `name_ko`, `manufacturer`, `manufacturer_ko`, `country`, `category`, `locomotion`, `status` (string), `release_year` (int64) |
| Dimensions and mass | `length_mm`, `width_mm`, `height_mm`, `weight_kg`, `payload_kg` (float64) |
| Motion and terrain | `max_speed_mps`, `min_speed_mps`, `wheel_diameter_mm`, `max_slope_deg`, `max_step_height_mm`, `stairs_max_riser_mm`, `min_turning_radius_mm`, `ground_clearance_mm`, `min_door_width_mm` (float64), `wheel_count`, `dof` (int64), `stairs` (string) |
| Power and charging | `runtime_h`, `battery_wh`, `battery_capacity_wh`, `charge_time_full_min` (float64), `battery_chemistry`, `dock_type` (string), `battery_swappable`, `auto_dock`, `opportunity_charging` (bool) |
| Protection | `ip_rating` (string) |
| Software and compute | `api_support`, `sdk_available`, `ros2_support` (bool), `sdk_name`, `compute_detail`, `compute_soc`, `api_access` (string), `compute_tops`, `compute_memory_gb` (float64), `onboard_compute`, `ros_support` (string), `ros_distros` (list<string>) |
| Features and provenance | `sensors`, `certifications`, `safety_standards`, `sources` (list<string>), `price_usd` (float64), `price_note`, `official_url`, `summary`, `verification`, `last_verified` (string) |
| Product lineage (issue #235) | `product_family` (string), `predecessor_ids`, `successor_ids` (list<string>), `lineage_source` (string) |
| Wikidata linkage (issue #250) | `wikidata_qid`, `maker_wikidata_qid` (string) |
| Launch calendar (issue #259) | `announced_date`, `preorder_open_date`, `first_delivery_date`, `ship_window` (string) |

Notes on particular columns:

- `verification` is the catalog's tri-state: `official` (checked against a maker source),
  `unconfirmed` (no maker source found yet) or null (not checked). At this build: 885 official,
  62 unconfirmed, 69 not recorded.
- `onboard_compute` and `ros_support` are booleans for most records, but 54 and 8 older records
  store free text in these fields in the source catalog (for example `NVIDIA Jetson Orin AGX 64GB`,
  `ROS 2`). They are written as strings to keep every stored value as it is: `"true"`, `"false"` or
  that stored text. Nothing was recast.
- `sources` lists the URLs the record cites; `official_url` is the maker's product page when one is
  recorded. `price_usd` is the legacy single undated price (null on records that carry dated
  `price_observations` in `data/robots.json`); it is not converted or normalised.
- Nested source-catalog objects (`sdk`, `sim_models`, `availability`, `interop`,
  `price_observations`, `variants`) are not flattened into these core columns; they stay in
  `data/robots.json`, the static JSON API (`data/api/`) and the full spec-sheet rows.
- `product_family` is the maker's own product family name; `predecessor_ids` / `successor_ids` list
  catalog ids the maker's page states as the previous / next model (reciprocal links); `lineage_source`
  is the maker page behind them, also in `sources`. A record the maker's page does not cover leaves
  these null — nothing is inferred, scored or ranked.
- `wikidata_qid` is the Wikidata item of the same robot, filled only where a Wikidata item verifiably
  matches the product (label, maker, release year); `maker_wikidata_qid` is the Wikidata item of the
  manufacturer from the repository's `data/wikidata_makers.json`. Both are identifiers only — no spec
  value is copied from Wikidata — and null when no match is verified. The repository also exports
  `data/wikidata_links.csv` (`id,qid,maker_qid`, one row per robot, empty when no match) for bulk
  Wikidata work and lists the unmatched robots in `data/reports/wikidata_unmatched.md` for a Wikidata
  editor to review.

- `announced_date`, `preorder_open_date`, `first_delivery_date` and `ship_window` are the launch
  milestones the maker states (issue #259): ISO dates and the maker's own shipping-window wording,
  each with its own maker source URL on the record (`<field>_source`). A field the maker does not
  state is null; a shipping window is never turned into a date.

### `robot_specs.parquet` — long form

One row per full-spec-sheet value stored in `data/specs/<robot_id>.json` (the complete published
spec sheet, beyond the core columns). Rows are grouped by `robot_id` (sorted) and keep the spec
sheet's own row order. A value that is null, empty or whitespace is **left out** — there are no
placeholder rows. A robot whose spec sheet holds two values for one key (different conditions, a
maker value and a conflicting one) keeps both rows.

| column | type | meaning |
| --- | --- | --- |
| `robot_id` | string | Robot id; joins `robots.parquet.id`. |
| `key` | string | Spec key exactly as stored in the spec sheet (vocabulary in `data/spec_keys.json`, definitions in `data/glossary.json` / `glossary.html`). |
| `label` | string | English label stored on the row. |
| `group` | string | Spec group stored on the row (Dimensions & Mass, Mobility & Performance, Power & Battery, …). |
| `value` | string | The stored value as text: `true`/`false`, `66`, `8.0`, `-20 to 45`. |
| `value_num` | float64 | Numeric mirror when the stored value is a number, else null. |
| `value_bool` | bool | Boolean mirror when the stored value is true/false, else null. |
| `unit` | string | Unit exactly as stored; null when the maker states none. |
| `source_url` | string | Maker source URL stored on the row (every row carries one). |
| `official` | bool | True only when the record's `verification` is `official`. |
| `verification` | string | The record's tri-state: `official`, `unconfirmed`, or null when unchecked. |
| `note` | string | Stored qualifier or condition; null when empty. |
| `ref` | string | Document section/page/table stored on the row; null when absent. |

## Quickstart (pandas, no key and no authentication)

Both files are plain static files on GitHub Pages, so pandas reads them straight from the URL:

```python
import io, urllib.request
import pandas as pd

BASE = "https://htcrefactor.github.io/robot-catalog/data/export/"
get = lambda name: io.BytesIO(urllib.request.urlopen(BASE + name).read())
robots = pd.read_parquet(get("robots.parquet"))
specs = pd.read_parquet(get("robot_specs.parquet"))

heavy = robots[(robots["category"] == "Quadruped") & (robots["payload_kg"] >= 10)]
print(heavy[["id", "name", "manufacturer", "payload_kg"]].sort_values("payload_kg", ascending=False))

print(specs[specs["robot_id"] == "boston-dynamics-spot"][["key", "value", "unit", "source_url", "official"]].head())
```

The same example is in `examples/load.py` and `docs/notebook.ipynb` at the repository root. With
Hugging Face `datasets` (once pushed to a dataset repo, `<owner>/robot-catalog` below):

```python
from datasets import load_dataset
robots = load_dataset("<owner>/robot-catalog", "robots", split="train")
specs = load_dataset("<owner>/robot-catalog", "robot_specs", split="train")
```

## Licence and attribution

The catalog data — including these two Parquet files — is published under
**[Creative Commons Attribution 4.0 International (CC BY 4.0)](https://creativecommons.org/licenses/by/4.0/)**.
You may share and adapt it, including commercially, with attribution, a link to the licence and a
note of any changes. Attribution line (include the snapshot version so readers know which build):

> Robot Catalog (https://htcrefactor.github.io/robot-catalog/), snapshot 2026.12.20, CC BY 4.0

Some humanoid prices, sales status and public tender prices come from **HumanoidStore open data**
(<https://humanoidstore.co/data>, CC BY 4.0); records built on it carry
`"data_source": "HumanoidStore open data (CC BY 4.0)"` in `data/robots.json` — keep that credit
when reusing those rows. Manufacturer and product names are trademarks of their owners; the catalog
is independent and not affiliated with or endorsed by them. The licence does not cover the site's
HTML/CSS/JavaScript, the Robot Catalog name, or any manufacturer's name, logo or photo. Full text:
`DATA-LICENSE.md`. Cite as in `CITATION.cff`:

> Robot Catalog contributors. *Robot Catalog: mobile robot specifications*. Dataset, CC BY 4.0.
> https://github.com/htcrefactor/robot-catalog

## Update cadence

The export is **generated on every catalog merge** — `scripts/merge.py` calls
`scripts/build_parquet.py` after writing `data/robots.json`, so the Parquet files are committed in
the same change as the data they describe. Never edit `robots.parquet` or `robot_specs.parquet` by
hand. The catalog's `meta.version` is the build date (`YYYY.MM.DD`, here `2026.12.20`); the site
rebuilds whenever records are added or corrected, typically at most daily. Each file's Parquet
key-value metadata records `robot_catalog_version`, `robot_catalog_updated`,
`robot_catalog_count`, `robot_catalog_spec_rows` and a content hash (`robot_catalog_export_hash`),
so a consumer can tell which build it holds. The build is deterministic: unchanged data produces
byte-identical files.

## Data rules

- **Only what the catalog already holds.** No value is estimated, converted, scored, ranked or
  added in the export. A value the maker does not publish is null in `robots.parquet` and absent
  from `robot_specs.parquet` (no placeholder, no zero).
- **Maker sources only.** Every spec row's `source_url` is the maker page, datasheet, manual, press
  release or lab paper stored on that row in `data/specs/<id>.json`. A value from a competitor,
  reseller or aggregator is never in the catalog and so never in the export.
- **Official flag.** `official` is true only where the record's `verification` is `official`;
  unconfirmed and unchecked records stay in the data with `official: false` and their
  `verification` value (`unconfirmed` or null). No unconfirmed record is dropped.
- **Scope.** Mobile robots only, including the Misc records the catalog keeps from competitor
  listings (never deleted). Arms, cobots, drones, toys, vacuums and static robots are out of scope.
- **No scoring.** No scores, ratings or rankings; `robots.parquet` is sorted by `id` and
  `robot_specs.parquet` by robot id and stored row order — orders, not rankings.
- **Conflicts and derived values** are recorded in the catalog's `notes`/`note` as the data rules
  in `data/SCHEMA.md` require; the export passes them through unchanged.

## Schema and links

- `data/SCHEMA.md` — every record field, unit and rule in the source catalog.
- `data/SPECS.md` — the full-spec-sheet format behind `robot_specs.parquet`.
- `data/glossary.json` / `glossary.html` — what each spec key means and its usual ambiguity.
- `data.html` — downloads, field list and code examples (EN/KO site).
- `CITATION.cff`, `DATA-LICENSE.md` — citation and licence.
- `scripts/build_parquet.py` — the generator (reads `data/robots.json` and `data/specs/*.json`).
- `scripts/validate.py` — CI check: `robots.parquet` row count must equal `data/robots.json`'s
  count, `robot_specs.parquet` must match the non-empty spec rows, columns and metadata must match
  the build.

## Pushing to Hugging Face (GitHub Action)

The dataset repository and the token belong to the repository owner; **no token or secret is ever
committed to this repository**.

1. **Create the dataset repo** on Hugging Face (for example `<owner>/robot-catalog`, dataset type,
   public). Nothing is uploaded until the first run below.
2. **Create a fine-grained write token** (Hugging Face → Settings → Access Tokens → Fine-grained,
   scope *Write access to contents of repositories* limited to that dataset repo) and add it to
   this GitHub repository as an Actions secret named **`HF_TOKEN`** (Settings → Secrets and
   variables → Actions → New repository secret).
3. **Add the dataset repo id as a repository variable** named **`HF_DATASET_REPO`**
   (Settings → Secrets and variables → Actions → Variables; e.g. `owner/robot-catalog`).
4. **Add the workflow** — copy the ready file `snapshots/hf-dataset.workflow.yml` to
   `.github/workflows/hf-dataset.yml` in the GitHub web editor (the Pickle GitHub App used for
   catalog automation has no `workflows` permission, so it cannot push workflow files itself). It
   uploads only `data/export/` (`robots.parquet`, `robot_specs.parquet`, `README.md`) to the
   dataset repo with the `huggingface_hub` CLI after a merge or on manual dispatch:

```yaml
name: Push Parquet export to Hugging Face
on:
  workflow_dispatch:
  push:
    branches: [main]
    paths:
      - "data/export/robots.parquet"
      - "data/export/robot_specs.parquet"
      - "data/export/README.md"
permissions:
  contents: read
jobs:
  upload:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - name: Install huggingface_hub
        run: pip install -U "huggingface_hub[cli]"
      - name: Upload data/export to the dataset repo
        env:
          HF_TOKEN: ${{ secrets.HF_TOKEN }}
          HF_DATASET_REPO: ${{ vars.HF_DATASET_REPO }}
        run: hf upload "$HF_DATASET_REPO" data/export . --repo-type dataset --commit-message "Robot Catalog ${{ github.sha }}"
```

Manual push from a checkout (same three files, token from your shell environment — never a file in
the repository):

```bash
pip install -U "huggingface_hub[cli]"
HF_TOKEN=... hf upload <owner>/robot-catalog data/export . --repo-type dataset
```

The `README.md` in this folder is the dataset card Hugging Face renders; its YAML frontmatter
declares the CC BY 4.0 licence, the two configs (`robots` → `robots.parquet`, `robot_specs` →
`robot_specs.parquet`) and the metadata. Keep this card and the Parquet files together when
re-uploading.
