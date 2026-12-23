# Changelog

Entries are dated (YYYY-MM-DD) and grouped as Substantive, Technical, or Fixed.
Each names the model and effort level that made the change.

## 2026-12-22

### Technical

- The library-sync backstop now runs weekly (Sundays 03:45) instead of daily;
  the worker still syncs after every intake. `BACKUP_STALE_HOURS` in
  `scripts/currency.py` goes from 36 to 8 days so the console's backup cards
  don't flag a weekly schedule as stale. README and script comments updated.
  (Claude Opus 5.5, effort not reported to the model; David asked for less
  frequent backups.)
- The organization-name check now lives in one module,
  `scripts/source_intake_orgs.py`, imported by `validate.py`, `regen-index.py`,
  `dashboard.py` and `migrate-institutional-authors.py`. They had four copies
  that had drifted apart. `install.sh` deploys it under the same filename.
  (Claude Opus 5.6, effort not reported to the model; the drift caused the
  rejections below.)

### Fixed

- Intakes by "Bloomberg Law" and "NSW Government" were rejected as people not in
  "Last, First" form. The validator also rejected organizations the index
  recognized, such as "World Economic Forum" and "Google DeepMind". (Claude
  Opus 5.6, effort not reported to the model; correct summaries were going to
  `_failed/_rejected/`.)
- Re-triaging a promoted preprint deleted its existing triage report before the
  run, so a failed run lost it and the next sync committed and pushed the
  deletion. The report is now replaced only by a complete new one, and a
  malformed report is no longer left in `triage/`. (Claude Opus 5.6, effort not
  reported to the model; found in a code review, not seen in production.)
- The dashboard's `/file/` route sends `Content-Security-Policy: sandbox` with
  HTML and SVG files, whose scripts could otherwise call the dashboard's POST
  routes, and `X-Content-Type-Options: nosniff` with every file. (Claude Opus
  5.6, effort not reported to the model; found in a code review, no such files
  are in the library.)
- Library sync had failed every run since 2026-12-18 (push and rsync). A
  `Host *` `IdentityAgent` line added to `~/.ssh/config` routed the NAS key
  through 1Password's agent, which can't get approval in an unattended launchd
  run. Fixed outside this repo with `IdentityAgent none` on the NAS host entry;
  a launchd run on 2026-12-22 pushed and mirrored cleanly. (Claude Opus 5.5,
  effort not reported to the model; backups were failing.)

## 2026-12-19

### Technical

- Default `MODEL` in `scripts/worker.sh` moved from `claude-sonnet-4-6` to
  `claude-sonnet-5-5`; the triage pass inherits it through `TRIAGE_MODEL`.
  README updated to match. (Claude Opus 5.5, low effort; keep the intake and
  triage calls on the current Sonnet release.)
