# DM state audit — 2026-07-27 (read-only, agent-produced, key claims spot-verified)
Status: PRELIMINARY except where noted. Verified by orchestrator: manuscript_dm_catalog.csv values (chromatica row), chromatica DSA stem 272_368 in uncorrected store.

See session transcript for full report. Headline findings:

1. SPLIT-BRAIN: pipeline/configs/bursts.yaml (self-described "single source of truth", placeholder dm_err 0.1) was never updated after the 2026-07-13 adoption of analysis/dm-joint-phase-v2/manuscript_dm_catalog.csv (CHIME phase-coherence primary). ~15 live consumers still read bursts.yaml (scattering priors, dm_preprocessing, scint config, ne2025 query, flux_cal). oran/isha moved ~0.13 from yaml values.
2. CHROMATICA DSA PRODUCT DM: dedispersed at 272.368 vs catalog 272.664 (-0.296), undocumented; fractional part identical to zach (262.368) — suspected copy/paste at product generation. Fit machinery parses stem so absolute DM fits are unaffected, but the product is ~5sigma_DSA off catalog.
3. CHIME fits near-circular: products pre-dedispersed at approximately the adopted DMs; injection matrix validates estimator but no offset-reference-DM recovery test on real data.
4. sigma_CHIME = 0.005 floor (not measurement) for 8/12 bursts.
5. Geometric-prior DM fit: physics exists (toa_crossmatch.py geometric delay DRAO-OVRO), but no likelihood couples DM to timing; window-sweep prototype lives untracked in ~/Developer/scratch/2026-07/chromatica-dm-window-review/ and its implied dDMs (up to +0.35) sit in the range refuted by PR #132 marker-dependence — a geometric-prior fit must model tau(nu) jointly or it reproduces the refuted result.
6. TOA estimator contract undefined (technical_review_triage_2026-07-15.md item open): marker, timescale (UTC/TT), topo/barycentric, ref freq unstated; _cntr_bpc cutout centring offset vs absolute time not in run_provenance.json.
7. dm_campaign battery provenance (per-burst JSON, provenance CSV) never produced; contact sheets only.
8. Fig1 dmcorr owner decision (approve uncorrected candidate, mark dmcorr needs_revision) still unexecuted.
9. dm-joint-phase-v2 pinned to FLITS feature branch agent/dm-phase-v2 (c07f1f16), superseded by pin movement — snapshot, not reproducible run.
10. +/-20 ms t0-prior bug: fixed upstream (FLITS #205, prior-spec v2); Stage-0 provenance recheck + independent revalidation of 14 harvested v2 products still open. JointTF lane, not DM lane.
