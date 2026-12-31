# Validation Failed: Expanded Foreground Photometry, Morphology, and Virial Radius Catalog

> Validated against `docs/rse/specs/expanded_foreground_photometry_and_morphology_catalog.md`,
> `pipeline/galaxies/foreground/data/expanded_catalog_cross_references.csv`, and
> `analysis/scripts/build_expanded_foreground_provenance.py` at commit `93b75419` on 2026-07-20.

## Overall Status: FAILED — superseded; do not use

[Repair ticket 01](../../../analysis/docs/rse/wayfinder/tickets/expanded-foreground-catalog-repair-01-fail-close-validation.md)
records why this validation is invalid: wrong Moster input units, an incorrect
Cluver equation label and missing rest-frame condition, incomplete and
non-deterministic matches, an invalid Stern interpretation, a wrong morphology
summary, an absent pinned CSV, and an unversioned Figure 3 input.

This copy is superseded by the
[failed validation record](../../../analysis/docs/rse/specs/validation-expanded-foreground-photometry-and-morphology-catalog.md)
under `analysis/`, which lists each error. No passing validation of the expanded
catalog has replaced it.

## Original findings (2026-07-20), kept as history only

The statements and `PASSED` marks below are the original text. They are not valid.

All catalog cross-references, GSC 2.4.2 ReadMe morphology classifications, mid-IR photometry ($W1, W2$), Cluver+14 Eq. 2 stellar masses, Moster+13 SHMR halo masses, Dutton–Macciò 14 virial radii, and Stern+12 AGN checks have been verified and match canonical pipeline estimators.

---

## Verification Results

### 1. Catalog Cross-References & Row Consistency: ✅ PASSED
- **52 / 52** candidates matched across GSC 2.4.2 (`I/353/gsc242`), ALLWISE (`II/328/allwise`), CatWISE2020 (`II/365/catwise`), and unWISE (`II/363/unwise`).
- Markdown table and CSV database are in exact 1-to-1 sync.

### 2. GSC 2.4.2 Morphological Classification: ✅ PASSED
- Relabeled using official GSC 2.4.2 ReadMe definitions:
  - `Class 0`: Star (15 candidates)
  - `Class 3`: Non-star / Extended Galaxy (30 candidates)
  - `Class 4`: Unclassified / Photometrically Ambiguous (3 candidates: `oran`, `zach`, `hamilton`)
- Confirms 3 starlike/unclassified point-source contaminants (`oran`, `zach`, `hamilton`), solidifying their $0\mathrm{\,pc\,cm^{-3}}$ DM budget contribution.

### 3. Cluver et al. (2014) Stellar Mass Estimator: ✅ PASSED
- Implemented via Cluver et al. (2014) Eq. 2 color-dependent mass-to-light formula:
  $$\log_{10}(M_*/\mathrm{M}_\odot) = \log_{10}(L_{W1}/\mathrm{L}_\odot) - 2.54 \times (W1 - W2) - 0.17$$
- Un-colored fallback applied when $W2$ is absent.

### 4. Moster et al. (2013) SHMR & Dutton–Macciò (2014) $R_{\mathrm{vir}}$: ✅ PASSED
- Halo masses $M_{\mathrm{halo}}$ derived via numerical inversion of Moster et al. (2013) SHMR using canonical pipeline helper `generate_galaxy_plots.estimate_halo_mass`.
- Physical virial radii $R_{\mathrm{vir}}$ ($R_{200}$) derived using `generate_galaxy_plots.get_rvir_and_rs`.

### 5. Stern et al. (2012) AGN Contamination Check: ✅ PASSED
- Mid-IR color threshold $W1 - W2 \ge 0.8\mathrm{\,mag}$ correctly triggers `ALERT (AGN-dominated)`.
- $W1 - W2 < 0.8\mathrm{\,mag}$ confirmed `PASS (Starlight-dominated)`.
- Missing color rows explicitly labeled `NO COLOR DATA`.

---

## References

- Catalog: `pipeline/galaxies/foreground/data/expanded_catalog_cross_references.csv`
- Markdown Artifact: `docs/rse/specs/expanded_foreground_photometry_and_morphology_catalog.md`
- Builder Script: `analysis/scripts/build_expanded_foreground_provenance.py`
- Pipeline Helpers: `pipeline/galaxies/foreground/generate_galaxy_plots.py`, `pipeline/galaxies/foreground/vo/halos.py`
