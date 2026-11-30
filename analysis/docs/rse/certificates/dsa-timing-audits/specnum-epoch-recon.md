# DSA-110 specnum epoch & trigger-time precision (2026-07-27)

Codex read-only investigation of public DSA-110 repos, independently verified
against the pinned sources (cluster_heimdall.py, pipeline.cu fetched and read).

## Time chain (Feb-2022-era pipeline)

- SNAP PPS arm records `armed_mjd` (SNAP_control/dsaX_snap.py).
- `utc_start` = hardware spectrum number at search-acquisition start (raw
  spectrum quantum q = 32.768 us).
- Heimdall search sample `itime`; T2: specnum = (itime - 1907) * 4.
- Exact trigger MJD = armed_mjd + (utc_start + specnum + 7628) * q / 86400.

## Precision finding (VERIFIED against code)

- mbheimdall streams candidates over socket as text: integer samp_idx AND
  samp_idx*dt via C++ default 6-sig-fig formatting (Pipeline/pipeline.cu:814-815).
- T2 builds mjds from the SERIALIZED seconds column: tab['mjds']/86400 + ret_time
  (T2/cluster_heimdall.py:73, ret_time from etcd armed_mjd/utc_start).
- At elapsed ~3500 s, 6 sig figs => 0.01 s quantum: T2 `mjds` (and hence .fil
  tstart, which is a further-rounded copy) carries ~5 ms real precision.
  The 11-decimal float64 rendering is false precision.

## Recoverability

- Integer specnum is exact; sub-us absolute time needs armed_mjd + utc_start.
- Those anchors are NOT in T2/T3/voltage-header candidate JSONs
  (look_after_dumps.py just renames the T2 dict; data_manager.py adds nothing).
- Candidates for surviving anchors: etcd telemetry dumps, DADA MJD_START run
  headers, mjd.dat, or ops logs on h23 / dsa-storage. Unchecked as of this note.

Raw Codex transcript: codex-findings-raw.md. Verification: pinned files in
session scratchpad; key lines quoted above.
