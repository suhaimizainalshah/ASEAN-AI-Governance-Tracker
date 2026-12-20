# Micro-skills: ASEAN AI Governance Tracker

One-line operational facts for agents working in this repo, in the
spirit of TokenEconomizer's micro-skill memory (arXiv:2610.22732):
read this instead of rediscovering commands and failure fixes.
Add a line whenever a command or fix is learned the hard way.

## Commands

- Build the site: `python3 build.py` (stdlib only; stops on any invalid row; writes index.html, data.json, tracker-data.json, feeds).
- Build a preview with the Review tab: `PREVIEW=1 python3 build.py`.
- Review pack for a data change: `python3 scripts/review_pack.py` (writes review/REVIEW-YYYY-MM-DD.md; read the pack, not the CSV diffs).
- Review checklist comparison: `python3 scripts/review_checklist.py <base.json> <head.json> --post`.
- Archive source pages: `python3 scripts/archive_sources.py`.
- Fetch visitor stats: `python3 fetch_stats.py`.

## Repo facts

- Source of truth is data/*.csv; data.json and tracker-data.json are build outputs — never hand-edit generated files, edit the CSVs and rebuild.
- index.html is generated from template.html + data; the "Page matches its template" check fails if the committed page was not rebuilt.
- Every row needs a source URL; unverifiable items go to the backlog, never into verified sections.
- The data term is "Instruments" (not policies/laws) in counts and copy.
- Never name schools in sexual-deepfake cases involving minors.
- Counts on stat cards are derived from rows; update copy only from a fresh build, never by hand.
- Benar Tanya reads this repo's data.json at runtime; a merged data change reaches the MCP server within its hourly cache, no redeploy needed.

## Workflow

- Branch + PR, never straight to main; merges are the owner's, after CI green is confirmed.
- CI on a PR: validate-data, link checks, Page matches its template, Review checklist, Review pack. A red link check can be an external host outage (e.g. a source site returning 502): re-check the URL directly before touching data.
- Tracker cadence: ASEAN weekly on Tuesdays (EU 3rd/5th Tuesdays, MENAT 1st).
- Paraphrase and cite; never copy source text into summaries.
