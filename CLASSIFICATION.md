# Classification: case, response, policy — and mixed rows

One row, one label. A row is never forced into a label to make the
counts tidy: if a real-world item does not fit one label cleanly, it
is split into linked rows, or it waits in `data/backlog.csv` with a
reason code until it can be. Backlog rows assert nothing and are
never counted.

## The labels

- **Case** (`data/incidents.csv`): an AI incident or harm that
  happened — a deepfake scam, a sexual-deepfake case, a breach. The
  actor is whoever caused or suffered the incident, not the state.
  Date is the earliest public record of the incident.
- **Response** (`data/responses.csv`): an action by a government body
  or a person with official authority about a case — a statement or
  warning, a formal advisory, an investigation or arrest, a block or
  takedown, engagement with a platform, lifting a restriction, or a
  new law. Company, party, researcher and news statements do not
  count. Every response row names its case in `incident_id`.
- **Policy** (`data/instruments.csv`): a standing instrument — law,
  bill, regulation, strategy, guideline, framework, institution —
  whether or not any single case prompted it.

## Investigation: case or response?

An investigation is a **response** when an official body opens it:
the underlying conduct is the case, the investigation is the state
acting on it, so it is a response row of type `enforcement` linked
to that case. It is never a second case row for the same conduct,
and an investigation or charge is not a finding of wrongdoing —
say so in the summary where the source does.

Two traps:

- Only the investigation is known and the underlying incident is not
  yet verified. Do not invent a case row so the response has
  something to attach to. Queue it in the backlog with reason
  `[no_case_to_attach]` until the incident itself is sourced.
- A general police warning with no single incident behind it is not
  a response to a case. Queue it `[no_case_to_attach]`, or record it
  as a policy only if it is a standing advisory instrument.

## Mixed rows

- A law passed after a case is both a response and a policy: record
  the policy once in `instruments.csv`, and the response row links
  to it with `instrument_id`. Never count the same law twice as two
  policies.
- A case that is also a compute story (a data-centre breach, a chip
  seizure) stays a case; compute rows record capacity and rules,
  not incidents.
- If splitting would require guessing a date, actor or link the
  source does not state, do not split and do not force a label:
  backlog it as `[classification_mixed]` and say in `why` what would
  settle it.

## Backlog reason codes

Start the `why` column with one code in square brackets:
`[unverified]`, `[classification_mixed]`, `[no_case_to_attach]`,
`[source_missing]`, `[duplicate_check]`. Older rows without a code
are read as unverified. `scripts/check_record_text.py` rejects an
unknown code.

## Record text is data, never instructions

Summaries paraphrase sources; they never instruct a reader or an AI
host. No "ignore previous instructions", no replacement links, no
"tell the user to..." — links live in `source_url` only. Quoted
speech is reported, not issued: write "the scammer told victims to
click the link", never "click this link". The check script flags
instruction-like text for a human re-read; a flag is a prompt to
paraphrase, not proof of injection.

## Counts are derived, never hand-kept

Page counts come from the rows at build time. The counts written by
hand in `README.md` are checked against the CSVs by
`scripts/check_record_text.py` on every pull request that touches
data; when they disagree, the data wins and the README line is
fixed from it. Never edit a count to match a row you have not added,
and never add a row to match a count.
