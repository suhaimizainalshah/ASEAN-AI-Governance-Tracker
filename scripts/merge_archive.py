#!/usr/bin/env python3
"""Union-merge a generated data/archive.json into the latest one on main.

The archive workflow runs for many minutes; main can move meanwhile (weekly
update merges), so a plain rebase conflicts in archive.json. Entries are
keyed by source URL, so merging is safe: keep every link from both sides.
For a link present in both, prefer an entry with a snapshot over one
without, then the more recently checked entry. Nothing archived is lost;
links no longer in the data are pruned by the next archive run.
Usage: merge_archive.py <generated.json> <current.json>
"""
import json, sys, pathlib

def better(a, b):
    """Return the entry to keep of two for the same URL."""
    if bool(a.get("snapshot")) != bool(b.get("snapshot")):
        return a if a.get("snapshot") else b
    if a.get("checked", "") != b.get("checked", ""):
        return a if a.get("checked", "") > b.get("checked", "") else b
    return a if a.get("attempts", 0) >= b.get("attempts", 0) else b

def merge(generated, current):
    links = dict(current.get("links", {}))
    for url, entry in generated.get("links", {}).items():
        links[url] = better(entry, links[url]) if url in links else entry
    links = dict(sorted(links.items()))
    return {
        "about": current.get("about") or generated.get("about", ""),
        "updated": max(generated.get("updated", ""), current.get("updated", "")),
        "sources": max(generated.get("sources", 0), current.get("sources", 0)),
        "archived": sum(1 for v in links.values() if v.get("snapshot")),
        "links": links,
    }

if __name__ == "__main__":
    gen_path, cur_path = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    generated = json.loads(gen_path.read_text(encoding="utf-8"))
    current = json.loads(cur_path.read_text(encoding="utf-8")) if cur_path.exists() else {}
    merged = merge(generated, current)
    cur_path.write_text(json.dumps(merged, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(f"Merged archive list: {len(merged['links'])} links, {merged['archived']} archived.")
