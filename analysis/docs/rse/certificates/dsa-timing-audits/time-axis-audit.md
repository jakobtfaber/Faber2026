# Time-axis / MJD provenance audit — 2026-07-27 (read-only, agent-produced; central claim verified)
Orchestrator verified: dsa_mjd vs filterbank_tstart_mjd deltas — the two 10-decimal rows (isha 0.0063 ms, wilhelm 0.0044 ms) show dsa_mjd IS the file-start time; other rows' deltas (up to 194 ms) are pure tstart decimal truncation.

Key facts:
- DSA native dt 32.768 us (6144x2500 = 81.92 ms cubes); CHIME 2.56 us baseband, stored 1024x32000 = 81.92 ms.
- Arrays carry NO absolute time; BurstDataset synthesizes t=0 and re-centres — array-start<->file-start offset lost.
- Cube builder (windowing/centring to *_cntr_bpc.npy) is UNVERIFIED_BUILDER — mapping sample 0 -> absolute epoch unrecoverable from code; must be re-derived by cross-correlating cube vs raw .fil/.h5 (raw on h17).
- CHIME anchor good: toa_unix_400 ~0.1 us, peak-referenced via chime_singlebeam.py (time0/ctime + peak index, bottom channel).
- DSA anchor BROKEN semantically: dsa_mjd = file start, consumed as arrival by compute_toa. Potentially tens-of-ms systematic. No DSA raw->UTC derivation path exists (no analogue of chime_singlebeam.py).
- bursts.yaml mjd = 3 decimals (86.4 s) — SEFD-epoch use only, never TOAs. Two conflicting DSA MJD stores, no cross-check test.
- No clock-offset/convention terms either site; UTC asserted, never verified; the one guarding test is vacuous (passes on rounding noise).
- +/-20 ms t0-prior issue is relative-window only; does not corrupt UTC anchors.
- Precision needed ~<=0.1 ms per anchor; numeric precision suffices (CHIME 0.1us, DSA 1us) — the MEANING of the DSA anchor is the blocker.

Gap list (blocking robust absolute TOAs): DSA reference-sample definition; DSA raw->UTC recompute path; per-cube absolute-time sidecars; cube-builder recovery/re-derivation; consistent tstart precision; single DSA MJD store + cross-check test; documented DSA-vs-CHIME timestamp convention; UTC-scale verification.
