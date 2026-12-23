# Per-spec field sources (`data/field_sources/<id>.json`, issue #222)

Every spec value on a robot record can link to the official maker page or document that states
it. The link for one value is a **field source**. One file per robot, `<id>.json` (the record's
`id` in `data/parts/*.json`), so the data batches (#223–#229) add files here and never touch
`data/parts/` or share a file with another batch.

```json
{
  "id": "1x-neo",
  "fields": {
    "height_mm": {
      "url": "https://www.1x.tech/neo",
      "locator": "Specs section",
      "quote": "Height 5'6\"",
      "checked": "2026-12-23"
    },
    "weight_kg": {
      "url": "https://www.1x.tech/neo",
      "locator": "Specs section",
      "quote": "66 lbs",
      "checked": "2026-12-23"
    },
    "max_speed_mps": {
      "url": "https://example.com/neo-datasheet.pdf#page=3",
      "locator": "p. 3, table 1",
      "quote": null,
      "checked": "2026-12-23",
      "derived": "km/h ÷ 3.6"
    }
  }
}
```

## Top level

| key | required | rule |
| --- | --- | --- |
| `id` | yes | the robot id; must equal the file name and exist in `data/parts/*.json` |
| `fields` | yes | object of `<spec field>` → source entry; an empty object links nothing (warning) |

No other top-level keys. Only files that name a real robot may live here, and only `<id>.json`
plus this `SCHEMA.md` — anything else fails `scripts/validate.py`.

## One entry

| key | required | rule |
| --- | --- | --- |
| `url` | yes | `https://` URL of the official maker source: the maker's own site, datasheet, manual, press release or lab paper. Deep link where possible (`#anchor`, `#page=N` for a PDF, `#:~:text=`). Never a competitor catalog, aggregator, marketplace or wiki (denylist in `scripts/field_sources.py`, plus every host a record lists in `seen_on`). |
| `locator` | recommended | where on the page the value is stated (section, table, page number), text, max 200 characters |
| `quote` | recommended | the short original wording or unit as printed, max ~80 characters (hard limit 120). A quote with the original unit catches conversion mistakes (`66 lbs` next to a kg value). May be `null` where the page prints a bare table. |
| `checked` | yes | `YYYY-MM-DD`, the day the source was read |
| `derived` | when derived | non-empty text of the conversion or calculation (for example `lbs ÷ 2.2046`, `V × Ah`). **Required whenever the record's `note` or `notes` says the value was computed, derived or calculated** (the same rule as the provenance badge on `robot.html`); `scripts/validate.py` fails without it. |
| `archive` | optional | Wayback copy, `https://web.archive.org/web/…`, when `data/archive.json` already holds one for that URL |
| `migrated` | optional | `true` only on an entry copied from an older group-level source URL by `scripts/migrate_field_sources.py`; it means the URL covers the whole group and the field-level locator was not confirmed. Never set by a data batch. |

## What the field key may be

Only a **real spec field that is non-null on the record**: a key from `SPEC_FIELDS` in
`scripts/field_sources.py` (dimensions, weight, payload, speed, DoF, runtime and battery,
IP rating, release year, terrain, safety, software/compute, sensors, image URL, legacy price).
A metadata key (`name`, `summary`, `sources`, `notes`, `verification`, …) and a field that is
`null` on that record fail validation: a value that is not stored cannot carry a source.

## Migration of the older group-level URLs

Records already carry a few single URLs for a group of values: `compute_source`, `safety_source`,
`terrain_source`, `ros_source`, `api_source`, `image_source` (issues #166, #186, #192).
`python3 scripts/migrate_field_sources.py` copies each URL onto every non-null spec field in its
group in `data/field_sources/<id>.json` with `"migrated": true` and the locator
`Group-level source (<field>); field-level locator not verified`. It never overwrites an existing
field entry. A record's single record-level `sources` URL is **not** auto-attributed to any field:
one URL covering a whole record is not evidence for one value. `data_source` is an attribution
text, not a URL, and is not migrated either.

## Merging into the catalog

`scripts/merge.py` reads every file here and writes into each record of `data/robots.json`:

- `field_sources` — the entries (only when the record has at least one), in `SPEC_FIELDS` order;
- `sourced_fields` — how many spec fields carry a field source (the count of entries);
- `filled_fields` — how many spec fields the record fills;
- `field_source_ratio` — `sourced_fields / filled_fields`, 0–1 (0 when nothing is filled).

These four keys are generated: never write them to `data/parts/*.json`, and a change in them does
not enter a record's history or the Atom feed. They are **coverage, not a score**: the site never
sorts, scores or ranks a robot or a field by it. The same map is merged into the static JSON API
(`data/api/makers/`, `data/api/categories/`) and flattened into the Parquet export
(`field_sources`, `sourced_fields`, `filled_fields`, `field_source_ratio` columns).

Coverage per category is counted in `data/stale_queue.json` (`meta.source_coverage`) and shown on
`freshness.html`.

## Zero files

A repository with no `data/field_sources/*.json` is valid: `scripts/validate.py` and the merge
pass with zero files, and every spec row on `robot.html` shows the muted “source not linked yet”
mark until a file adds a link.

## Checking

```
python3 scripts/validate.py                       # all of the rules above + robots.json merge
python3 scripts/test_field_sources.py             # validation, merge, migration, denylist, zero-file
python3 scripts/check_field_sources.py --base origin/main   # warning-only CI check (see below)
```

`scripts/check_field_sources.py` warns when a PR changes (or adds) a spec value in `data/parts/`
without adding or updating that field's entry in `data/field_sources/<id>.json`. It is
warning-only for now: it prints `WARN:` lines and exits 0. CI runs it from `scripts/validate.py`
when `GITHUB_BASE_REF` is set, and the same step is in `snapshots/validate.workflow.yml` for the
workflow owner to copy.
