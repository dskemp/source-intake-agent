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

### Fixed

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
