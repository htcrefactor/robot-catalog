#!/usr/bin/env python3
"""ID aliases for permalink stability (issue #276).

`data/aliases.json` maps an old robot id to the current record that absorbed or replaced it
(`old_id -> current_id`). Every target must be a record in `data/robots.json`; an old id that is
still a current record id is never an alias key. The map is a plain JSON object, sorted by key, so
the build stays deterministic.

Who uses it:
- `assets/app.js` (`aliasResolve`, `aliasLoad`, `aliasNoticeHTML`) resolves an old id on robot.html
  (with a "moved from <old_id>" notice), shortlist, worksheet and the scatter explorer;
- `scripts/merge.py` adds an alias when a record id disappears between two snapshots and the new
  record keeps the old id in its `variants` list (`from_merge`);
- `scripts/build_api.py` publishes `data/api/aliases.json`;
- `scripts/build_llms.py` lists the aliases in `llms.txt`;
- `scripts/validate.py` fails on a silent id loss: an id seen in an earlier release / baseline
  (git history of data/robots.json, data/CHANGELOG.json, data/history/*.json) that is neither a
  current record nor an alias key.

The historical id scan reads git only when the repository is available and full enough
(`git rev-parse --is-shallow-repository`); the committed baselines (`CHANGELOG.json`,
`data/history/*.json`) still apply in a shallow clone, so CI never breaks on a missing history.
"""
import glob
import json
import os
import subprocess

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HISTORY_LIMIT = 10  # alias chains are one hop in practice; guard against a cycle


def path(root=ROOT):
    return os.path.join(root, "data", "aliases.json")


def load(root=ROOT):
    """The alias map from data/aliases.json ({} when the file is absent or unreadable)."""
    p = path(root)
    if not os.path.exists(p):
        return {}
    try:
        with open(p, encoding="utf-8") as f:
            doc = json.load(f)
    except Exception:
        return {}
    return doc if isinstance(doc, dict) else {}


def dump(aliases):
    """Deterministic JSON text: keys sorted, two-space indent, trailing newline."""
    clean = {k: aliases[k] for k in sorted(aliases) if isinstance(k, str) and isinstance(aliases[k], str)}
    return json.dumps(clean, ensure_ascii=False, indent=2) + "\n"


def write(root, aliases):
    """Write data/aliases.json (keys sorted). Returns the map written."""
    with open(path(root), "w", encoding="utf-8", newline="\n") as f:
        f.write(dump(aliases))
    return aliases


def resolve(old_id, aliases):
    """Follow an alias chain: returns the current id (or old_id itself when it is not an alias)."""
    cur = old_id
    seen = set()
    for _ in range(HISTORY_LIMIT):
        if not isinstance(cur, str) or not cur or cur in seen:
            return old_id
        if not isinstance(aliases, dict) or cur not in aliases:
            return cur
        seen.add(cur)
        cur = aliases[cur]
    return old_id


def check_structure(aliases, current_ids):
    """Problems with the alias map itself: shape, self-mapping, target missing, old id still live."""
    err = []
    if not isinstance(aliases, dict):
        return ["data/aliases.json must be a JSON object mapping old_id -> current_id"]
    current_ids = set(current_ids)
    for k in sorted(aliases):
        v = aliases[k]
        if not isinstance(k, str) or not k.strip():
            err.append("data/aliases.json: empty or non-string old id %r" % (k,))
            continue
        if not isinstance(v, str) or not v.strip():
            err.append("data/aliases.json: %s must map to a non-empty current_id string" % k)
            continue
        if k == v:
            err.append("data/aliases.json: %s maps to itself" % k)
        if k in current_ids:
            err.append("data/aliases.json: old id %s is still a current record id — an alias key must be an id that is no longer in the catalog" % k)
        if v not in current_ids:
            err.append("data/aliases.json: %s -> %s, but %s is not a record in data/robots.json" % (k, v, v))
        if resolve(k, aliases) != v and v in aliases:
            err.append("data/aliases.json: %s -> %s is a chain; map directly to a current record id" % (k, v))
    return err


# ---- historical ids: what was ever a record id (for the no-silent-id-loss rule) ----
def _changelog_ids(root):
    p = os.path.join(root, "data", "CHANGELOG.json")
    if not os.path.exists(p):
        return set()
    try:
        with open(p, encoding="utf-8") as f:
            doc = json.load(f)
    except Exception:
        return set()
    entries = doc if isinstance(doc, list) else (doc.get("releases") if isinstance(doc, dict) else [])
    out = set()
    for e in entries or []:
        if not isinstance(e, dict):
            continue
        for k in ("added", "updated", "removed", "changed_fields"):
            v = e.get(k)
            if isinstance(v, list):
                out.update(x for x in v if isinstance(x, str) and x)
            elif isinstance(v, dict):
                out.update(x for x in v if isinstance(x, str) and x)
    return out


def _history_ids(root):
    out = set()
    for p in sorted(glob.glob(os.path.join(root, "data", "history", "*.json"))):
        try:
            with open(p, encoding="utf-8") as f:
                d = json.load(f)
            rid = d.get("id") if isinstance(d, dict) else None
        except Exception:
            rid = None
        out.add(rid if isinstance(rid, str) and rid else os.path.basename(p)[:-5])
    return out


def _git_ids(root):
    """Every record id in every committed data/robots.json. Returns (ids, note)."""
    if not os.path.isdir(os.path.join(root, ".git")):
        return set(), "no git checkout"
    try:
        shallow = subprocess.check_output(
            ["git", "-C", root, "rev-parse", "--is-shallow-repository"],
            stderr=subprocess.DEVNULL, timeout=20).decode().strip() == "true"
        commits = subprocess.check_output(
            ["git", "-C", root, "log", "--format=%H", "--", "data/robots.json"],
            stderr=subprocess.DEVNULL, timeout=60).decode().split()
    except Exception:
        return set(), "git unavailable"
    out = set()
    for c in commits:
        try:
            raw = subprocess.check_output(
                ["git", "-C", root, "show", c + ":data/robots.json"],
                stderr=subprocess.DEVNULL, timeout=30)
            doc = json.loads(raw)
        except Exception:
            continue
        for r in (doc.get("robots") or []) if isinstance(doc, dict) else []:
            if isinstance(r, dict) and isinstance(r.get("id"), str) and r["id"]:
                out.add(r["id"])
    return out, ("shallow clone" if shallow else "%d commit(s)" % len(commits))


def historical_ids(root=ROOT):
    """(ids, note): every id seen in the committed baselines and in the git history of robots.json."""
    changelog = _changelog_ids(root)
    history = _history_ids(root)
    git_ids, git_note = _git_ids(root)
    ids = set(changelog) | set(history) | set(git_ids)
    return ids, "CHANGELOG %d, history %d, git %s (%d)" % (len(changelog), len(history), git_note, len(git_ids))


def no_loss_errors(root, current_ids, aliases):
    """No silent id loss: every id seen in an earlier release/snapshot must still be a record or an
    alias key whose target is a current record."""
    current_ids = set(current_ids)
    hist, _note = historical_ids(root)
    err = []
    for old in sorted(set(hist) - current_ids):
        if old not in aliases:
            err.append("data/aliases.json is missing an alias for %s: it was a record id in an earlier release/snapshot and is no longer in data/robots.json — map it to the current record (old_id -> current_id) or restore the record" % old)
    return err


def from_merge(previous_ids, robots, aliases):
    """Carry aliases forward when a record id disappears in a merge (issue #276).

    A disappeared id is mapped when a record in `robots` keeps it in its `variants` list (the
    catalog's own record that the old id was folded into); an existing alias is kept; a removed
    id with no such target is reported as unresolved and never guessed. Returns
    (aliases, added, unresolved) where `added` is a sorted list of (old_id, current_id).
    """
    out = dict(aliases or {})
    by_variant = {}
    for r in robots:
        rid = r.get("id") if isinstance(r, dict) else None
        if not isinstance(rid, str) or not rid:
            continue
        for v in r.get("variants") or []:
            vid = v.get("id") if isinstance(v, dict) else None
            if isinstance(vid, str) and vid and vid != rid:
                by_variant.setdefault(vid, rid)
    current = {r.get("id") for r in robots if isinstance(r, dict) and isinstance(r.get("id"), str)}
    added = []
    unresolved = []
    for rid in sorted(set(previous_ids) - current):
        if rid in out:
            continue
        tgt = by_variant.get(rid)
        if tgt and tgt in current and tgt != rid:
            out[rid] = tgt
            added.append((rid, tgt))
        else:
            unresolved.append(rid)
    return out, added, unresolved
