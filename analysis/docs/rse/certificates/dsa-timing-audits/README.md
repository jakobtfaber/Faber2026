# DSA-110 timing & data-hygiene audit receipts

Audit narrative from the 2026-07-27 timing/data-hygiene campaign, promoted
from the session working directory `~/Data/Faber2026/review/` so it is
versioned and searchable. File names are canonical (undated, unversioned);
each document carries its own date and status inside.

Machine-readable products these receipts describe live at stable paths under
`~/Data/Faber2026/dsa110/`:

- `trigger_mjd_microsecond_recovery.json` — microsecond-recovered trigger
  MJDs, all 12 bursts (current version carries the versionless name;
  superseded copies archived as `.json.v1`/`.json.v2`).
- `origin-metadata/` — per-burst capture JSONs plus the dsa-storage and h17
  header/ledger captures.
- `manual-bad-channels/zach-chime/` — approved CHIME bad-row masks, review
  bundle, and zap-review figure.
- `README-TIME-AXIS-WARNING.md` — the .fil/T2 time-axis trap warning.

Contents:

- `origin-metadata-summary.md` — capture summary with the three correction
  sections (tstart rounding; ±5 ms serialization; clock-rate refutation and
  final recovery).
- `dm-state-audit.md`, `time-axis-audit.md`, `timing-consistency-pass.md`,
  `dedup-checksums.md` — the four data-hygiene audits.
- `chromatica-dsa-redisp.{md,json,png}` — chromatica differential
  re-dedispersion receipt (DM 272.368 → 272.664 pc cm⁻³) with parameters
  and diagnostic figure.
- `specnum-epoch-recon.md` — timing-chain derivation with code pins.
- `token-ambiguity-inrun-resolution.md` — in-run token-ambiguity resolution.
- `adversarial-review-usec-recovery.txt` — adversarial review of the
  microsecond recovery (verdict: arithmetic SURVIVES; runtime TSAMP evidence
  still outstanding — corrected values PRELIMINARY for absolute-UTC claims).
