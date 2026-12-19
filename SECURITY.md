# Security

The ASEAN AI Governance and Safety Tracker is a static website: a page built from `template.html` and the CSV files under `data/` by `build.py`, published on GitHub Pages. This file says how to report a security problem with it.

## Reporting a problem

Open an issue on this repository's GitHub issue tracker:

https://github.com/suhaimizainalshah/ASEAN-AI-Governance-Tracker/issues

Please keep the first report brief: what you found, where, and how to reproduce it. Do not include secrets or personal data in a public issue. If a report needs detail that should not be public, say so in the issue and the maintainer will agree a private route with you before you share it.

Corrections to records (a wrong date, a missing development, a better source) are welcome as ordinary issues with the row ID and a source link; they are not security reports.

## Scope

In scope:

- The published page and its code (`template.html`, `index.html`, `map.js`, `map.css`, `compute.js`, `chart-builder.js`), including how record data is rendered in the browser.
- The build and validation code (`build.py`, `fetch_stats.py` and the scripts under `scripts/`) where a weakness could let unsafe content into the published page or its data exports.
- The data files in this repository (`data/`, `data.json`, `tracker-data.json`) where an entry itself creates a security problem, for example a link that does not go where it claims.

Out of scope:

- The third-party source sites linked from records. Report problems with those sites to their owners.
- GitHub Pages, GoatCounter, Pagefind and other third-party platforms and libraries: report those to their maintainers, though a note here is welcome if this site's use of them is the problem.
- The EU and MENAT tracker repositories, which have their own issue trackers.

## Supported versions

Only the current `main` branch and the live site built from it are supported. There are no maintained release branches; fixes land on `main` and the site is rebuilt from it.

## What to expect

This is a small, single-maintainer project. Reports are read and acted on on a best-effort basis, with no guaranteed response time. A report that shows a concrete problem (a reproduction, an affected file or record) will be acted on faster than a general concern. Confirmed fixes are made in the open in this repository, and the reporter is credited in the fix commit unless they ask not to be.
