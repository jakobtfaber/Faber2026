# Receipt — chromatica DSA differential re-dedispersion (2026-07-27)

**Objective:** correct chromatica's DSA products from DM 272.368 (suspected copy of zach's
fractional part) to the catalog DM 272.664 by differential re-dedispersion,
ΔDM = +0.296 pc cm⁻³. Phase: repair (data remediation), single writer in
`~/Data/Faber2026/dsa110/`. No original file modified, deleted, or renamed.

## Method

- Frequency axis from `pipeline/scattering/configs/telescopes.yaml` + `burstfit.py`:
  6144 channels, df = 0.03051757812 MHz, row 0 = fch1 = 1498.75 MHz (descending),
  dt = 32.768 µs.
- Delay convention matches `burstfit.py` (`DM_DELAY_MS = 4.148808` ms GHz² (pc cm⁻³)⁻¹,
  reference = top of band, 1498.75 MHz): Δt(ν) = 4.148808 ms × ΔDM × (ν_GHz⁻² − ν_ref⁻²).
- Max extra delay (bottom of band, 1311.28 MHz): 0.1675 ms = 5.11 samples — fractional,
  so channels were shifted earlier by **linear-interpolation fractional shift**, not
  integer `np.roll` (sub-sample residual up to 0.5 samples would otherwise remain across
  the band).
- Edge handling: samples shifted in from beyond the array end are **NaN** (trailing edge
  of each channel; ≤6 samples). Applied identically to both files.
- Intra-channel smearing difference from ΔDM: ~0.033 µs at the bottom of the band —
  negligible vs dt = 32.768 µs.
- Script: scratchpad `redisp.py` (this session); machine-readable receipt:
  `chromatica-dsa-redisp-20260727.json` alongside this file.

## Files

| | corrected store | uncorrected |
|---|---|---|
| input | `DSA_bursts/chromatica_dsa_I_272_368_2500b_cntr_bpc.npy` | `DSA_bursts/uncorrected/chromatica_I_272_368_2500b.npy` |
| input sha256 | `93658a33b0facbc3f753480ea48d216b572cc2e0f8b7adaf7f61b92fdd7fe533` | `68c8f347a963af9d0ac8c9a62de92beadfe76cbb64112d91516255fb5d6a95be` |
| output | `DSA_bursts/chromatica_dsa_I_272_664_2500b_cntr_bpc.npy` | `DSA_bursts/uncorrected/chromatica_I_272_664_2500b.npy` |
| output sha256 | `e7d37a19e667e12558e0420af2f2591bc0e54af5efc574175bb1bdd55a70750e` | `540453967058d10a3620549b6f9629edb5c1e7bf3e22f1cc8ab41d9b9028ee8d` |
| dtype | float64 (preserved) | float64 (preserved) |

## Verification — VERIFIED (both checks improve)

Band-summed peak S/N proxy ((max − median)/MAD):

- corrected store: **26.1 → 31.5**
- uncorrected: **26.2 → 31.3**

Sub-band arrival drift (band split in 4, cross-correlation lag vs top quarter, samples):

- corrected store: [3, 3, 5] → **[0, 1, 0]**
- uncorrected: [2, 3, 5] → **[−1, 1, 0]**

The residual dispersive drift collapses to ≤1 sample and the profile sharpens, consistent
with 272.664 being the better dedispersion DM. Diagnostic figure:
`chromatica-dsa-redisp-20260727.png` (before/after profiles, both files).

Note: fully masked (all-NaN) channels in the inputs propagate unchanged (numpy
"mean of empty slice" warnings during diagnostics; harmless).

## Disposition

272_368 originals retained untouched. New 272_664 products written alongside per sibling
naming convention. Anything consuming these should note the products remain
per-instrument dedispersed with the applied DM in the filename stem.
