# Reproduce the delivered result

Working directory on h23: `/media/ubuntu/ssd/jfaber/freya_localization/direct-astrometry-20261030/`.
Python: `/home/ubuntu/anaconda3/envs/casa38/bin/python3`.

## From retained fitted products

```sh
export PATH=/home/ubuntu/anaconda3/envs/casa38/bin:$PATH
python3 infer_position.py epochmix- plane 10 96 7 100
python3 verify_numerics.py
python3 build_deliverables.py
python3 assemble_notebook.py
python3 -m jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=600 freya_direct_localization.ipynb
```

The posterior calculation uses approximately 461,000 covariance states and 300,000 seeded draws. It requires substantially more memory than the review notebook. The notebook reads retained computations and checks the quoted result; execution alone does not repeat visibility imaging or validate the sky model.

## Earlier stages and controls

`image_epoch.py` constructs six CASA reference images using the first seven integrations, with source-specific point-spread responses. It depends on `../qualification-20261030/voltage-full-rebuilt.ms`, the frozen `bridge_sample.csv`, and `epoch-metadata.json`. Existing CASA image directories are retained; rerun imaging in a separate sibling directory with the same relative inputs to avoid overwriting products. `fit_epoch.py` fits images and performs calibration recoveries. `match_rfc.py` and `make_epoch_mixed.py` establish the mixed catalog. `time_transfer.py` uses the retained early/late source fits. `infer_position.py` consumes the resulting epochmix products. `validate_fresh.py` runs the additional 1400 recovery tests. `simulate_broad_prior.py` runs the separate-seed broad-prior controls; `simulate_inference.py` retains the earlier narrower-prior stress failure. Full-capture and WSClean products are diagnostics rather than the headline calibration.

All source scripts and intermediates remain here. `provenance.json` hashes the code, catalogs, fit products and primary FITS images and records the software versions. Original visibility provenance and earlier failed qualification remain in the sibling qualification directory. This is reproducibility of derived products, not owner certification of the raw layer.

HTML was exported on the Mac with `uvx --from nbconvert jupyter-nbconvert --to html freya_direct_localization.ipynb` because the existing CASA environment has an incompatible nbconvert HTML dependency. Its environment was not modified.
