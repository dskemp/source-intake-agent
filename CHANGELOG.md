# Changelog

Entries are dated (YYYY-MM-DD) and grouped as Substantive, Technical, or Fixed.
Each names the model and effort level that made the change.

## 2026-12-19

### Technical

- Default `MODEL` in `scripts/worker.sh` moved from `claude-sonnet-4-6` to
  `claude-sonnet-5-5`; the triage pass inherits it through `TRIAGE_MODEL`.
  README updated to match. (Claude Opus 5.5, low effort; keep the intake and
  triage calls on the current Sonnet release.)
