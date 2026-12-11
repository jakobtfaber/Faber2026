# Reproduction

Working directory on h23: `/media/ubuntu/ssd/jfaber/freya_localization/qualification-20261030/`.
Python: `/home/ubuntu/anaconda3/envs/casa38/bin/python3`. WSClean 2.6; exact package versions in `provenance.json`.

The review notebook reads saved results. Run `build_qualification_notebook.py`, then `jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=300 freya_localization_qualification.ipynb` with the CASA environment on PATH.

Heavy-image reproduction should use a fresh private sibling directory, retaining these outputs. Copy source `field.ms` and rebuild the full-voltage data using `rebuild_full.py` (CASA split DATA, then apply the same B0 calibration). Do not reuse the failed `voltage-full.ms` copy. The tested `localization.py` lives in `../revision-20261030/`; original reference FITS and catalog are in `../230325aaag/`. Source-data authority is recorded in `evidence-notes.md` and input hashes.

Executed imaging commands:

```sh
wsclean -j 8 -mem 10 -weight briggs 0.5 -name field-wide -size 8192 8192 -scale 4asec -minuv-l 200 -niter 5000 -auto-threshold 3 -no-update-model-required -data-column DATA field.ms
wsclean -j 4 -mem 10 -weight briggs 0.5 -name voltage-wide -size 8192 8192 -scale 4asec -minuv-l 200 -niter 1000 -auto-threshold 3 -no-update-model-required -data-column CORRECTED_DATA voltage-full-rebuilt.ms
```

Then `beam_check.py` fits each central point-spread response. `finish_images.py` records the restoration and measurement commands; its process IDs are session-specific and must not be reused as a generic launcher. Restore each existing model onto its residual using the central beam shape from `wide-beam-check.json`; preserve the automatic-beam images as diagnostics. Run `measure_catalog.py` on central-beam and dirty images with tags `field`, `field-dirty`, `voltage`, `voltage-dirty`. Run `evaluate_local.py`, `compare_transfer.py`, and `variance_sensitivity.py`.

`frozen_sample.csv` and `protocol.md` preserve the exact original sample and roles. Do not regenerate or retune the sample after seeing residuals. `freeze_sample.py` records its derivation from the cached NVSS catalog. The annular background and Gaussian-beam positional scales are approximate and do not establish calibrated errors.

`provenance.py` records source and result hashes. `field-copy-hashes.json` separately preserves the verified non-lock-file identity of the field copy before imaging. Hashing is not a raw-data trust certification. The source catalog units are documented at https://heasarc.gsfc.nasa.gov/W3Browse/all/nvss.html.
