# Timing-framework consistency pass — Faber2026 manuscript, analysis, pipeline

Date: 2026-07-27. Task: repowire ask-501396c6 (coordinator relaying the owner).
Constraints honored: no TOA fit, no cross-match run, no commit, no push, no
Overleaf sync — all edits are uncommitted working-tree changes in the Faber2026
parent checkout; nothing else was modified.

## Dirty-state inventory at start (read-only)

- Faber2026 parent: `main`, behind `origin/main` by 6 (docs/figures commits,
  none touching timing prose — verified via `git log main..origin/main`);
  dirty: `AGENTS.md`, `CLAUDE.md` (owner's response-style edits —
  separate-active, untouched), `analysis` (submodule on another lane's branch
  `h17-postreorg-inventory` — untouched), untracked `status/` (timing lane's
  working summary — in scope, updated).
- analysis submodule: branch `h17-postreorg-inventory`, untracked `archive/`
  — untouched (separate-active lane).
- pipeline submodule: detached HEAD at pin — untouched.

## Documents audited

1. `sections/toa.tex` (methods: TOA crossmatching, conventions, budget).
2. `sections/methods.tex`, `sections/appendix.tex`, `sections/results.tex`,
   `sections/budget.tex` (grep audit: no contradicting timing claims found).
3. `status/TOA-ANALYSIS-STATUS.md` (parent repo, untracked working summary).
4. `analysis/docs/rse/specs/dsa-trigger-mjd-timing.md` (landed earlier today;
   re-read: current-truth-only, consistent — no change needed).
5. `pipeline/CONTEXT.md`, `analysis/CONTEXT.md` (grep audit: no timing-claims
   contradictions; "trigger" hits are statistical-trigger policy, unrelated).
6. `pipeline/crossmatching/chime_singlebeam.py`,
   `pipeline/crossmatching/toa_crossmatch.py` + pinned products
   (`toa_crossmatch_results.json`, `notebook_reproduction_fixture.json`) —
   read as evidence, not modified.

## Contradictions found and corrected (working tree only)

1. `status/TOA-ANALYSIS-STATUS.md` — DSA half was stale on three points:
   (a) trigger recovery described as "conditional … still being checked on
   H23" → now verified (12/12, production arithmetic, zero mismatches in
   150,627 surviving rows; in-run confirmation for zach and whitney);
   (b) the convention block stated the refuted 32.768-µs counter tick /
   131.072-µs search interval → corrected to 65.536 µs per counter tick,
   262.144 µs per search sample, with the explicit warning that the 32.768-µs
   display-filterbank sample must not be used in trigger arithmetic;
   (c) the DSA open gate → closed, replaced by the true remaining item: the
   pinned cross-match products still consume archived (uncorrected) MJDs.
   CHIME half was already consistent and was strengthened with the explicit
   "never substitute 2.56 µs or zero for the unquantified clock systematic"
   rule.
2. `sections/toa.tex` — the conventions paragraph named the DSA TOA "the
   catalog arrival time" with no provenance and let the printed precision
   stand implicitly. Inserted a passage that (i) separates the four layers
   (raw time-coordinate provenance / trigger- or frame-time reconstruction /
   model-fit statistical uncertainty / cross-observatory absolute-clock
   systematic), (ii) states the DSA serialization rounding (up to ±5 ms) and
   its µs-level counter-based recovery, (iii) states that the tabulated
   residuals still use the archived timestamps and inherit that rounding,
   and (iv) states that CHIME's internal coordinate (native 2.56 µs) is not a
   clock-accuracy statement and assigns no numerical CHIME absolute
   uncertainty. No numerical result, table value, or verdict was changed.

## Verification performed

- DSA claims: checked against `trigger_mjd_microsecond_recovery_v3_FINAL.json`
  (12/12 VERIFIED, corrections −4.7…+4.6 ms, ~1 µs floor) and
  `token-ambiguity-inrun-resolution-20260727.md` (in-run confirmations).
- "Pinned products use archived MJDs": verified directly —
  `pipeline/crossmatching/toa_crossmatch_results.json` `dm_mjd` = 59617.80850364017
  (zach) and 60369.37095224303 (casey) are the uncorrected archived `mjds`
  values byte-for-byte.
- CHIME claims: verified against `pipeline/crossmatching/chime_singlebeam.py`
  — `CHIME_BASEBAND_SAMPLE_TIME_S = 2.56e-6` (line 15),
  `CHIME_DEFAULT_REFERENCE_FREQUENCY_MHZ = 400.0` (line 16), UTC coordinate
  from `time0.ctime + ctime_offset` (line 73). Live H5 files are on h17 and
  were not re-opened; the local pipeline reader is the consuming contract.
- Manuscript build: `latexmk -pdf -gg` exit 0, `main.pdf` 37 pages; new prose
  confirmed present in the PDF via pdftotext.

## Remaining contradictions / scientific gates (not resolvable in this pass)

1. **Budget tension (owner-facing):** the σ_clock ∼ 1 ms term in the timing
   budget is smaller than the now-quantified DSA serialization rounding
   (up to ±5 ms, per-burst corrections −4.7…+4.6 ms) inherited by the pinned
   residuals (raw residuals −2.7…+8.4 ms; weighted-mean network shift
   +2.1 ± 0.9 ms). Re-evaluating the residuals and the constant-offset test
   with the recovered µs-precision MJDs is a gated analysis step (explicitly
   out of scope here: no cross-match rerun). Until then the manuscript
   correctly states the provenance and the inheritance, but the budget's
   σ_clock magnitude is not re-derived.
2. **CHIME absolute clock:** CANFAR acquisition/timing provenance still
   unrecovered; no numerical CHIME absolute uncertainty may be quoted.
3. **Isha:** trigger-MJD verified via era-bracketed bit-exact arithmetic only
   (no surviving same-run records) — already stated in the timing note.
4. **Landing:** all edits here are uncommitted by instruction; committing the
   two parent-repo files (and whether `status/` should be tracked at all) is
   an owner/coordinator decision.
