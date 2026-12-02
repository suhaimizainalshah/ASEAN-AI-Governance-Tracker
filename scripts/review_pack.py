#!/usr/bin/env python3
"""Build the review pack for a pull request: one readable Markdown file listing every new, changed or
removed row, with its source link, plus the backlog movement and the counts before and after.

    python3 scripts/review_pack.py BASE_DATA.json HEAD_DATA.json --date YYYY-MM-DD --out review/REVIEW-YYYY-MM-DD.md [--decisions DECISIONS.txt] [--title "Weekly update"]

BASE_DATA.json and HEAD_DATA.json are data.json built from the main branch and from the pull-request
branch (for example: git show main:data.json > /tmp/base.json; git show <branch>:data.json > /tmp/head.json).
The pack is committed on the PR branch and linked from the PR body, so the reviewer reads this file
instead of the CSV diffs. Ticking happens in the Review checklist comment on the PR (see REVIEWING.md),
not in this file: task lists in a file are not checkable on github.com.

--decisions DECISIONS.txt (optional) inserts the judgement calls for this run, one per line, into the
"What needs your decision" section. Without it the section says none were flagged.

Uses only the Python standard library. The describe() wording matches scripts/review_checklist.py,
so the pack and the checklist comment always describe a row the same way.
"""
import argparse
import hashlib
import json
import re
import sys

KINDS = [("incidents", "Cases"), ("responses", "Official responses"), ("instruments", "Policies")]
COMPUTE_KINDS = [("measures", "Compute measures"), ("sites", "Compute sites"), ("profile", "Compute profile")]


def fingerprint(row):
    return hashlib.sha1(json.dumps(row, sort_keys=True, ensure_ascii=False).encode("utf-8")).hexdigest()[:10]


def clean(text, n=140):
    t = re.sub(r"\s+", " ", str(text or "")).strip().replace("|", "/")
    return t if len(t) <= n else t[: n - 1].rstrip() + "…"


def describe(kind, r):
    if kind == "incidents":
        what, where = r.get("title"), r.get("country")
    elif kind == "responses":
        what, where = f"{r.get('actor', '')}: {r.get('summary', '')}", f"on case {r.get('incident_id', '')}"
    else:
        what, where = r.get("short_title") or r.get("title"), r.get("jurisdiction")
    src = r.get("source_url")
    link = f" [{clean(r.get('source_title') or 'Source', 70)}]({src})" if src else " (no source link)"
    return f"**{r.get('id')}** {clean(what)} ({clean(where, 40)}, {r.get('date', 'no date')}).{link}"


def show_change(old, new):
    o, n = clean(old, 100000), clean(new, 100000)
    if isinstance(old, str) and isinstance(new, str) and (len(o) > 120 or len(n) > 120):
        i = 0
        while i < min(len(o), len(n)) and o[i] == n[i]:
            i += 1
        j = max(o.rfind(" ", 0, i), n.rfind(" ", 0, i))
        cut = j + 1 if j > 40 else 0
        o2 = ("…" + o[cut:]) if cut else o
        n2 = ("…" + n[cut:]) if cut else n
        return f"{o2[:300]!r} → {n2[:300]!r}"
    return f"{clean(old, 200)!r} → {clean(new, 200)!r}"


def field_changes(old, new):
    changes = []
    for key in sorted(set(old) | set(new)):
        if old.get(key) != new.get(key):
            changes.append(f"{key}: {show_change(old.get(key), new.get(key))}")
    return changes


def diff_rows(base, head):
    b = {r["id"]: r for r in base if "id" in r}
    h = {r["id"]: r for r in head if "id" in r}
    added = [h[i] for i in sorted(h) if i not in b]
    changed = [(b[i], h[i]) for i in sorted(h) if i in b and fingerprint(h[i]) != fingerprint(b[i])]
    removed = [b[i] for i in sorted(b) if i not in h]
    return added, changed, removed


def section(out, title, added, changed, removed, describe_fn):
    if not (added or changed or removed):
        return
    out.append(f"## {title}")
    out.append("")
    if added:
        out.append(f"### New ({len(added)})")
        for r in added:
            out.append(f"- {describe_fn(r)}")
        out.append("")
    if changed:
        out.append(f"### Changed ({len(changed)})")
        for old, new in changed:
            out.append(f"- {describe_fn(new)}")
            for c in field_changes(old, new):
                out.append(f"  - {c}")
        out.append("")
    if removed:
        out.append(f"### Removed ({len(removed)}), listed for information")
        for r in removed:
            out.append(f"- {describe_fn(r)}")
        out.append("")


def main(argv):
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("base", help="data.json from the main branch")
    p.add_argument("head", help="data.json from the pull-request branch")
    p.add_argument("--date", required=True, help="date of the update, YYYY-MM-DD")
    p.add_argument("--out", required=True, help="where to write the review pack")
    p.add_argument("--title", default="Weekly update", help="short title for this update")
    p.add_argument("--decisions", help="text file with one judgement call per line")
    args = p.parse_args(argv)

    base = json.load(open(args.base, encoding="utf-8"))
    head = json.load(open(args.head, encoding="utf-8"))

    counts = []
    for kind, name in KINDS:
        counts.append((name, len(base.get(kind, [])), len(head.get(kind, []))))
    counts.append(("Backlog", len(base.get("backlog", [])), len(head.get("backlog", []))))
    comp_b, comp_h = base.get("compute", {}), head.get("compute", {})
    for kind, name in COMPUTE_KINDS:
        counts.append((name, len(comp_b.get(kind, [])), len(comp_h.get(kind, []))))
    counts.append(("Events", len(base.get("events", [])), len(head.get("events", []))))

    out = [f"# Review pack — {args.date} ({args.title})", "",
           "Read this instead of the CSV diffs. For each row, open its source and check the date, the actor "
           "and the summary against what the source actually says. Tick rows in the **Review checklist** "
           "comment on the pull request, not here — that comment is the official record (see REVIEWING.md).",
           "",
           "## Counts",
           "",
           "| What | Before | After | Change |",
           "| --- | ---: | ---: | ---: |"]
    for name, b, h in counts:
        d = h - b
        out.append(f"| {name} | {b} | {h} | {'+' if d > 0 else ''}{d if d else '—'} |")
    out.append("")
    out.append("## What needs your decision")
    out.append("")
    if args.decisions:
        for line in open(args.decisions, encoding="utf-8"):
            line = line.strip()
            if line:
                out.append(f"- {line}")
    else:
        out.append("_None flagged by this run. Any judgement calls are in the pull request body._")
    out.append("")

    for kind, name in KINDS:
        added, changed, removed = diff_rows(base.get(kind, []), head.get(kind, []))
        section(out, name, added, changed, removed, lambda r, k=kind: describe(k, r))

    # Backlog: keyed by the item text, which is its only identifier.
    b_back = {r["item"]: r for r in base.get("backlog", []) if "item" in r}
    h_back = {r["item"]: r for r in head.get("backlog", []) if "item" in r}
    back_added = [h_back[i] for i in sorted(h_back) if i not in b_back]
    back_removed = [b_back[i] for i in sorted(b_back) if i not in h_back]
    back_changed = [(b_back[i], h_back[i]) for i in sorted(h_back)
                    if i in b_back and fingerprint(h_back[i]) != fingerprint(b_back[i])]
    if back_added or back_changed or back_removed:
        out.append("## Backlog")
        out.append("")
        if back_added:
            out.append(f"### Added to the backlog ({len(back_added)}) — not verified well enough to publish")
            for r in back_added:
                line = (f"- **{clean(r['item'], 120)}** ({clean(r.get('country'), 30)}, "
                        f"{r.get('priority', 'no priority')})")
                if (r.get('why') or '').strip():
                    line += f". Why it is unverified: {clean(r.get('why'), 200)}"
                out.append(line)
            out.append("")
        if back_changed:
            out.append(f"### Backlog notes changed ({len(back_changed)})")
            for old, new in back_changed:
                out.append(f"- **{clean(new['item'], 120)}**")
                for c in field_changes(old, new):
                    out.append(f"  - {c}")
            out.append("")
        if back_removed:
            out.append(f"### Left the backlog ({len(back_removed)}) — verified into the data, or dropped")
            for r in back_removed:
                line = f"- **{clean(r['item'], 120)}** ({clean(r.get('country'), 30)})"
                if (r.get('why') or '').strip():
                    line += f". Why it was there: {clean(r.get('why'), 200)}"
                out.append(line)
            out.append("")

    for kind, name in COMPUTE_KINDS:
        added, changed, removed = diff_rows(comp_b.get(kind, []), comp_h.get(kind, []))
        section(out, name, added, changed, removed,
                lambda r, k=kind: f"**{r.get('id')}** {clean(r.get('title') or r.get('name') or r.get('question'))} "
                f"({clean(r.get('jurisdiction') or r.get('country'), 40)}, {r.get('date', r.get('checked_on', 'no date'))})."
                + (f" [{clean(r.get('source_title') or 'Source', 70)}]({r['source_url']})" if r.get('source_url') else " (no source link)"))

    added, changed, removed = diff_rows(base.get("events", []), head.get("events", []))
    section(out, "Events", added, changed, removed,
            lambda r: f"**{r.get('id')}** {clean(r.get('title'))} (onset {r.get('onset', 'no date')}).")

    out.append("## How to review this pack")
    out.append("")
    out.append("1. Read the counts. A big jump should have an obvious cause in the sections below.")
    out.append("2. Spot-check two or three rows: open the source link and confirm the date, the actor and the summary.")
    out.append("3. Check the backlog additions: each one should say why it is unverified.")
    out.append("4. Check nothing vanished without a reason: removed rows are listed, and the pull request body should say why.")
    out.append("5. Answer the items under \"What needs your decision\", if any, then tick the rows in the checklist comment and merge when the checks are green.")
    out.append("")
    out.append("_Generated by `scripts/review_pack.py` from the main branch and the pull-request branch. "
               "It lists only what changed; the full data is in `data/`._")
    text = "\n".join(out).rstrip() + "\n"
    with open(args.out, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"Wrote {args.out}")


if __name__ == "__main__":
    main(sys.argv[1:])
