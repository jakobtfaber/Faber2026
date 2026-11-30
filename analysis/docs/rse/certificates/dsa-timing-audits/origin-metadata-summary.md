# DSA-110 origin metadata capture — 2026-07-27

Reachability (updated 2026-07-27, later capture): h17 OK (all data below). h23: still UNREACHABLE — `host lxd110h23.pro.pvt` → NXDOMAIN network-wide; jump-forwarding to it refused ("Stdio forwarding request failed: Session open refused by peer"). dsa-storage: NOW REACHABLE via `ssh -o HostName=dsa-storage.ant.pvt dsastorage` (the stored `dsa-storage.ovro.pvt` hostname was stale; fixed in dotfiles ssh config). See "dsa-storage capture" section below — origin T2/T3 records recovered for 12/12 bursts (11 T2 JSONs + 1 T3 JSON; casey by .fil header only).

| burst | obs id | tstart MJD (h17 .fil, full stored precision) | tsamp s | fch1 / foff / nchans | nbeams | origin cand. DM | origin cand. MJD | sha256 (full, ledger 2026-07-21) |
|---|---|---|---|---|---|---|---|---|
| casey | 240229aaad | 60369.37095 | 3.2768e-05 | 1498.75 / -0.03051757812 / 6144 | 198 | UNAVAILABLE | UNAVAILABLE | 8eb6070654387536… |
| chromatica | 240203aacl | 60343.83182 | 3.2768e-05 | 1498.75 / -0.03051757812 / 6144 | 162 | UNAVAILABLE | UNAVAILABLE | 0e8959debce82776… |
| freya | 230325aaag | 60028.071691 | 3.2768e-05 | 1498.75 / -0.03051757812 / 6144 | 141 | UNAVAILABLE | UNAVAILABLE | c813f6aa741eb37c… |
| hamilton | 230913aaao | 60200.20716 | 3.2768e-05 | 1498.75 / -0.03051757812 / 6144 | 190 | UNAVAILABLE | UNAVAILABLE | 88a7b71f595f93f3… |
| isha | 221113aaao | 59896.3865109765 | 3.2768e-05 | 1498.75 / -0.03051757812 / 6144 | 153 | UNAVAILABLE | UNAVAILABLE | 6b70d1cf3341c100… |
| johndoeii | 230814aaas | 60170.360927 | 3.2768e-05 | 1498.75 / -0.03051757812 / 6144 | 93 | UNAVAILABLE | UNAVAILABLE | 8246bbc96d5348b6… |
| mahi | 240122aaag | 60331.10428 | 3.2768e-05 | 1498.75 / -0.03051757812 / 6144 | 125 | UNAVAILABLE | UNAVAILABLE | 316718f6de89d557… |
| oran | 220506aabd | 59705.597013 | 3.2768e-05 | 1498.75 / -0.03051757812 / 6144 | 180 | UNAVAILABLE | UNAVAILABLE | c22a72dd96b639d0… |
| phineas | 230307aaao | 60010.378858 | 3.2768e-05 | 1498.75 / -0.03051757812 / 6144 | 218 | UNAVAILABLE | UNAVAILABLE | 8724d346f89722e2… |
| whitney | 220310aaam | 59648.241721 | 3.2768e-05 | 1498.75 / -0.03051757812 / 6144 | 150 | UNAVAILABLE | UNAVAILABLE | e72aef49b31aa463… |
| wilhelm | 221203aaaa | 59916.0017508958 | 3.2768e-05 | 1498.75 / -0.03051757812 / 6144 | 109 | UNAVAILABLE | UNAVAILABLE | 7120d95d4acc8ebc… |
| zach | 220207aabh | 59617.808504 | 3.2768e-05 | 1498.75 / -0.03051757812 / 6144 | 136 | UNAVAILABLE | UNAVAILABLE | 074cf21a9b8c7120… |

Notes:
- All 12 files: 503316768 bytes, 32-bit, 6144 chans, fch1 1498.75 MHz, foff -0.03051757812 MHz, tsamp 3.2768e-05 s, telescope_id 66, source_name 'source' (no per-burst coordinates), NO refdm field — the SIGPROC headers carry no DM.
- tstart precision varies: isha (59896.3865109765) and wilhelm (59916.0017508958) carry ~10 significant decimals; the other ten are rounded to 5-6 decimals as stored in the header itself (these are the exact doubles in the files, not display rounding).
- Per-burst 'nbeams' differs (93-218) — likely repurposed as beam number of detection.
- The numeric suffix on the old staging dirs (e.g. zach_..._210456524) is the CHIME event id, recorded per burst above.
- zach anomaly: staging dir name carried chromatica's obs id (240203aacl); file content is genuinely zach (220207aabh, MJD 59617.8085 = 2022-02-07). zach authority fil is bit-identical to the independent Level3 staging copy at dsa_filterbanks/220207aabh/Level3/ (md5-1MB and full sha256 agree) — one genuine origin cross-check achieved.
- Origin candidate DM/MJD (T3 JSONs on h23:/dataz/dsa110/T3/ and dsa-storage) NOT recovered — hosts unreachable non-interactively; re-run from an interactive session with the h17 key passphrase loaded into an agent. [SUPERSEDED same day — dsa-storage reached; see section below.]

## dsa-storage capture — 2026-07-27 (second pass)

Source: dsa-storage.ant.pvt, read-only. Canonical per-candidate tree:
`/mnt/data/dsa110/candidates/candidates/<candname>/{Level2,Level3,other}` (125 candidate dirs; all 12 paper bursts present). T2 trigger JSON at `Level2/voltages/T2_<cand>.json`; Level3 holds `<cand>_dev_polcal_{I,Q,U,V}.fil`. Verbatim records + parsed .fil headers + first-1MB md5: `dsastorage_capture.json` (raw remote dump: `dsastorage_capture_raw.json`).

Origin trigger records (T2 JSON `mjds` = trigger MJD, distinct from .fil `tstart` = file start; for these products the header tstart was set equal to the trigger mjds, rounded to the header's stored double — so tstart is NOT an independent file-start time):

| burst | cand | trigger MJD (T2 `mjds`) | detection DM | snr | ibeam | source of record |
|---|---|---|---|---|---|---|
| zach | 220207aabh | 59617.80850364017 | 263.0 | 59.9635 | 135 | T2 JSON |
| whitney | 220310aaam | 59648.24172074433 | 462.657 | 68.41 | 149 | T2 JSON |
| oran | 220506aabd | 59705.59701292354 | 396.651 | 48.9187 | 179 | T2 JSON |
| isha | 221113aaao | 59896.386510976576 | 411.027 | 9.92514 | 152 | T2 JSON |
| wilhelm | 221203aaaa | 59916.00175089585 | 602.715 | 223.712 | 108 | T2 JSON |
| phineas | 230307aaao | 60010.37885771851 | 608.854 | 89.536 | 217 | T2 JSON |
| freya | 230325aaag | 60028.071690572535 | 914.359 | 55.9231 | 140 | T2 JSON |
| johndoeii | 230814aaas | 60170.36092675556 | 696.411 | 45.0684 | 92 | T2 JSON |
| hamilton | 230913aaao | 60200.20715808301 | 518.59 | 16.0543 | 189 | T2 JSON |
| mahi | 240122aaag | 60331.10428001275 | 957.973 | 8.90358 | 124 | T2 JSON |
| chromatica | 240203aacl | 60343.83182194854 | 272.407 | 38.8813 | 161 | T3 JSON (`Level3/240203aacl.json`; T2 JSON also present) |
| casey | 240229aaad | 60369.37095 (from .fil tstart only, 5-dp precision) | NOT FOUND | — | 197 (nbeams−1) | no T2/T3 JSON on dsa-storage |

h17 cross-check (Level3 `_dev_polcal_I.fil` vs h17 authority copies; tstart + size + first-1MB md5):
- 9/12 bit-identical in first 1 MiB and same size/tstart: zach, whitney, oran, isha, wilhelm, phineas, freya, johndoeii, hamilton.
- mahi and casey: identical headers/tstart/size but DIFFERENT first-1MB md5 (h17 bf3edf64…/46f1ad3e… vs dsa-storage 464f850b…/5d1e940b…) — plausibly different polarization-calibration runs; treat h17 files as a distinct product generation, but trigger MJD/DM above are unaffected (they come from T2 JSON / header).
- chromatica: NO `_dev_polcal_*.fil` on dsa-storage (Level3 holds only the T3 JSON); h17's chromatica fil has no dsa-storage counterpart to compare. Raw per-beam `Level2/filterbank/240203aacl_*.fil` (256 beams) do exist.
- ibeam vs nbeams: header `nbeams` = T2 `ibeam`+1 for every burst with a T2 record (confirms nbeams is repurposed as detection beam).

casey exhaustive negative (so this search is not repeated): `240229aaad/` contains ONLY `Level3/` with the 4 polcal .fil (copied to dsa-storage 2025-02-12); no Level2, no T2/T3 JSON, no `other/`. Searched: `/mnt/data/dsa110/T2/` (date dirs end 2022-06), `/mnt/data/dsa110/T3/` (corr dirs, 2020–2021 era), `/mnt/data/dsa110/T4/candidates/` (223 timestamped dirs, none in 2024-02/03, no `*240229*`), `/mnt/data/bckuph23data/` (h23 backup: dsa110/{T1,T3,voltage,candplots} span 2021–2022 only; no `*240229*` at depth ≤4). The casey T2 record presumably lived on h23 (unreachable) or the live cluster.

h23 BLOCKED: `host lxd110h23.pro.pvt` → NXDOMAIN (2026-07-27); ssh jump-forward attempt → "Stdio forwarding request failed: Session open refused by peer". Partial mitigation: `/mnt/data/bckuph23data` on dsa-storage is an h23 backup, but it predates the 2022-11→2024 bursts' records except what is already in `candidates/candidates/`.

## Correction (2026-07-27, later session)

Earlier claim "tstart == trigger MJD (µs precision)" is corrected: full-precision
re-read of the .fil header doubles (struct repr, h17) shows tstart stores a
ROUNDED copy of the trigger MJD — casey 5 dp (~1 s), most bursts 6 dp (~86 ms),
isha/wilhelm 10 dp (~10 µs). The only full-precision trigger time is T2 `mjds`
(double, ~11 decimal digits ≈ 1 µs floor at MJD~6e4; float64 cannot resolve a
12th decimal digit). Anchor TOAs to T2 `mjds`, never the .fil header. For sub-µs
absolute time use integer `specnum` × tsamp from a known spectrum-counter epoch,
or a split (int MJD + seconds-in-day) representation downstream.
Full-precision tstart values per burst:
casey 60369.37095 | chromatica 60343.83182 | freya 60028.071691
hamilton 60200.20716 | isha 59896.3865109765 | johndoeii 60170.360927
mahi 60331.10428 | oran 59705.597013 | phineas 60010.378858
whitney 59648.241721 | wilhelm 59916.0017508958 | zach 59617.808504

## casey gap CLOSED (2026-07-27, later session)

h23 (lxd110h23) found alive at 10.42.0.232 via MAAS (DNS registration lost;
pool `dataz` re-imported readonly after reboot). Recovered
T2_240229aaad.json: mjds=60369.37095224303 (full double, ~µs), specnum=34373444,
dm=491.554, snr=93.8694, ibeam=197, ibox=2. Trigger-MJD coverage now 12/12.
h17 casey .fil matches the h23 original (md5 first-1MB 46f1ad3eeff8b1629340d47f5e4b1f07,
size 503316768); the divergent casey copy is on dsa-storage, not h17.
Bonus: casey raw voltage dumps (16 subbands) survive on h23.

## Second correction (2026-07-27): trigger-MJD precision is ~5 ms, not µs

T2 `mjds` = etcd anchor + Heimdall's TEXT-serialized elapsed seconds (6 sig
figs, pipeline.cu:814-815; cluster_heimdall.py:73). At hour-scale elapsed
times the serialization quantum is 0.01 s => real precision ~5 ms for ALL 12
trigger MJDs. Integer specnum is exact; sub-ms recovery needs armed_mjd +
utc_start (never archived in candidate products). See
../specnum-epoch-recon/result.md.

## Microsecond trigger MJDs recovered arithmetically (2026-07-27)

Owner required µs precision (issue #271). The Heimdall 6-sig-fig serialization
error is exactly invertible: elapsed_exact = (specnum/4 + 1907) x 131.072 us is
integer arithmetic; T_exact = mjds_T2 + (elapsed_exact - round6(elapsed_exact))/86400.
All 12 computed in trigger_mjd_microsecond_recovery.json (corrections -4.7..+4.6 ms,
all within the predicted +/-5 ms bound; zach +237.440 us matches an independent
derivation). Residual uncertainty ~1-3 us from float64 storage of mjds and T2's
internal float64 sums. Assumptions verified in pinned code: heimdall search
dt = 4 x 32.768 us; C++ default 6-sig-fig ostream serialization
(pipeline.cu:814-815); armed_mjd = integer UTC second (dsaX_snap.py sync_time).

## Adversarial review verdict (2026-07-27)

Arithmetic recovery SURVIVES attacks 2-6 (column mapping, rounding equivalence
for these 12, samp_idx==itime, gulp/first_idx, float64 ~us floor). UNRESOLVED:
(1) runtime Heimdall TSAMP per observation (read from live DADA header; 1 ppm
error -> ms at hour-scale elapsed) and (7) deployed commit identity per burst.
Overall: conditional — µs claim requires archived runtime TSAMP evidence.
Full log: adversarial-review-usec-recovery.log. TSAMP evidence hunt on h23
in progress.

## THIRD correction (2026-07-27): q is 65.536 us, first recovery REFUTED, v2 issued

Empirical regression of mjds vs specnum in five surviving T2 CSVs (220319aaeb,
220726aabn, 220831aaaj, 230307aaao, 240203aacl; 2022-03..2024-02; 20+ segments)
gives q = 65.536 us per specnum unit (ratio 2.000000 vs the 32.768 us assumed
earlier; heimdall dt = 262.144 us, matching trigger-filterbank tsamp headers).
trigger_mjd_microsecond_recovery.json is REFUTED/STALE; use
trigger_mjd_microsecond_recovery_v2.json. Validation: for chromatica and
phineas (surviving CSVs) an independent anchor-mode route reproduces v2 to
<=0.63 us. Per-burst status: 2 VERIFIED, 7 SAFE (token boundary margin),
3 AT-RISK (zach, whitney, isha: worst case exactly +/-10 ms token flip;
CHIME cross-timing can arbitrate). zach also predates the earliest CSV by
6 weeks (era extrapolation).

## AT-RISK resolved: producer arithmetic identified bit-exactly (2026-07-27)

Exhaustive model grid against all 5 surviving T2 CSVs found the deployed
arithmetic: dt_f32 = float32(float32(262.144)*1e-6), token =
%g(float32(float32(itime)*dt_f32)). Result: ZERO token mismatches in 150,627
rows spanning 2022-03..2024-02 (anchor support 100.000% within 2 us on every
CSV; zero 10 ms flips). The +/-10 ms token-flip ambiguity is eliminated;
trigger_mjd_microsecond_recovery_v3_FINAL.json marks all 12 bursts VERIFIED
(values identical to v2 - now proven, not assumed). Remaining caveats: ~1 us
float64 storage floor; zach is 6 weeks before the earliest CSV (whitney 9 days)
with zero counter-evidence for an era change.

## Addendum (2026-07-27, later session): zach and whitney are no longer era-extrapolated

The era-extrapolation caveat in the THIRD-correction section above (and in the
`_derivation` note of `trigger_mjd_microsecond_recovery_v3_FINAL.json`) is
SUPERSEDED for zach and whitney: it was written when the earliest surviving
regression CSV (2022-03-19) postdated both bursts. Producer records from each
burst's OWN observing run were subsequently recovered and re-verified with an
independent implementation (fresh remote fetch; struct-based float32, no
numpy): zach — sibling triggers 220207aabe/aabg in
`/mnt/data/bckuph23data/dsa110/T3/2022_2_6_19_34_4/` give the identical
segment anchor 59617.72753211239 (max spread 0.000 us; ±10 ms alternatives
displace ±9999.8 us); whitney — six rows spanning four tokens in
`/mnt/data/dsa110/T2/2022_3_10_1_19_25/cluster_output1646891314.cand` give the
identical anchor 59648.18748984155. Both tokens are therefore confirmed
in-run, not extrapolated. Isha remains the only burst verified by
era-bracketed arithmetic alone. Evidence and arithmetic:
`token-ambiguity-inrun-resolution-20260727.md`. The v3 JSON's numerical
values are unaffected (they were already correct); only its narrative
caveat text is stale and is superseded by this addendum.
