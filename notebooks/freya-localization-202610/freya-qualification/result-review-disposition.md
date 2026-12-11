# Result review disposition

Independent review loaded scientific-rigor-2026-10-24-v2 and assessed the interim evidence. That review preceded final imaging counts and the additional pointing-centre controls; it is not a sign-off on those later results.

Accepted: wait for dependencies; record input image identities; distinguish catalog-associated peaks from detection-significance claims; make unknown absolute voltage flux scaling explicit; check search-window anchoring; retain coherent low-threshold offsets only as diagnostics. The report generator now requires image-processing-complete.json and reads actual results, never infers pending counts. Three strong additional transfer pairs now exist; the final report must not call transfer wholly untested.

The normal PGTOL optimizer message in rejected rows indicates convergence at the forbidden window edge, not optimizer failure. The library combines those conditions in its error text. Code inspection establishes the cause; no accepted peak is silently discarded solely because PGTOL convergence occurred. Original library retained unchanged. The catalog search is initialized at the actual image maximum, not the reference position; shifted-window test separately checks anchoring.

Do not accept reviewer's claim that absent 150 mJy emission is physically impossible or establishes a phase mismatch: primary-beam attenuation and unverified flux normalization matter. No calibrated absolute flux claim was made. The 236.6 mJy northern source is substantially farther from the pointing centre than the bright southern sources, so catalog integrated flux alone does not diagnose a processing error. The original 0.365/0.373 arcsec and model-shift numbers are supported by the prior revision results, supplied in the final evidence package.

The report's exclusion concerns a newly validated total uncertainty at Freya. It does not claim that all explicitly conditional scientific results require universal calibration. The original source-error and spatial assumptions remain insufficiently supported for promoting its numbers as the burst uncertainty.
