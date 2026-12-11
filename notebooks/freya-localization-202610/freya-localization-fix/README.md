# Freya localization revision — 2026-10-30

Open `freya_localization_revised.ipynb`. It supersedes the numerical claims in the original notebook. Scientific status: exploratory, conditional on an unvalidated astrometric calibration model; not vetted for manuscript use.

Implemented: absolute fractional-pixel peak coordinates; FITS world-coordinate conversion; FK5/J2000 to ICRS transformation; spherical east/north offsets; explicit peak and scatter optimization checks; removal of the artificial scatter floor; fitted-correction uncertainty in marginal prediction errors; variance profiles, finite-sample simulations, model/selection/error sensitivity, and leave-one-out diagnostics.

The RA-linear primary fit gives approximately 0.365/0.373 arcsec conditional east/north errors. The spatial-plane alternative moves the correction by about 1.29 arcsec east; two leave-one-out residuals exceed four estimated standard deviations. These stress tests reject treating the primary error bars as a robust final localization uncertainty. They are not significance tests. See `results.json` for full precision and the notebook for assumptions.

Preserved evidence: `original_remote.ipynb`, `original_mac_markdown.ipynb`, `original_build_nb.py`, `original_recipe.ipynb`, and `original_fit_review.txt`. The original files one directory above remain unchanged. Failed execution logs retain the frame-metadata and edge-peak problems encountered during implementation.

Rebuild on h23 from this directory:

```sh
/home/ubuntu/anaconda3/envs/casa38/bin/python3 test_localization.py
/home/ubuntu/anaconda3/envs/casa38/bin/python3 build_revised_nb.py
/home/ubuntu/anaconda3/envs/casa38/bin/jupyter nbconvert --execute --inplace --ExecutePreprocessor.timeout=600 freya_localization_revised.ipynb
```

All inputs are under the owner's existing working copy `../230325aaag/`. Input hashes and source-copy comparisons are in `inputs.json`; the exported burst pixels are checked against the CASA image. This does not certify the original voltage or calibration provenance. The notebook preserves warnings rather than suppressing them. No repository, manuscript, or upstream data changes were made.

Peer-review files record fresh read-only Claude reviews of the Codex implementation. Execution and source identity are checked separately. Remaining scientific work: justify calibrator membership and spatial transfer near the target declination, then validate uncertainty coverage with independent evidence.
