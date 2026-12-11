# Freya / 230325aaag: usable conditional localization

Independent audit passed for conditional quotation; see final-review.txt and review-disposition.md. No manuscript draft was edited.

**ICRS position: 05h52m45.433285s +74d12m00.367843s.** The 68 percent marginal position intervals are east -1.71/+1.60 arcsec and north -1.12/+0.97 arcsec. These are asymmetric credible intervals, not Gaussian standard deviations.

**Recommended quotation: a 95 percent credible ellipse with semiaxes 8.1 and 5.8 arcsec, position angle 87 degrees east of north.** The outward-rounded ellipse contains 95.11 percent of the posterior-predictive samples. Its full axis lengths are 16.2 and 11.6 arcsec. The result is conditional on the spatial and noise model below; it is deliberately broader than the disputed approximately 0.4 arcsec errors.

## Why this result differs

We fitted source-centred, zero-deconvolution CASA images of six compact continuum references directly in the voltage data. Four references have unique RFC2026c counterparts; two retain NVSS positions. No source was excluded for its astrometric residual. Local point-spread responses and real-background injections replace catalog-flux or annular-background shortcuts for measurement uncertainty.

The reference positions move coherently by about 2.6 arcsec east at the reference declinations (about 2.3 arcsec at Freya) between the early and late halves of the 1.9-second capture. CASA reproduces that shift independently of WSClean. A full-capture correction is therefore inappropriate for the burst. The adopted seven-integration reference window has mean time 2023-03-25 01:43:14.035323 UTC, only 0.030859 seconds before the burst. The remaining interpolated correction is +0.071 arcsec east and +0.001 arcsec north, with uncertainty propagated. Stored visibility weights change the window mean by less than a microsecond. The physical origin of the drift is not established.

## Statistical meaning

The two-coordinate astrometric field is a plane in a common tangent projection. The likelihood includes unequal empirical source-error covariances, catalog errors, the uncertain common fraction of NVSS calibration errors, and an additional correlated spatial-scatter term. Spatial coefficients are analytically marginalized. Extra-scatter standard deviations have broad half-Student-t priors with three degrees of freedom and scale 10 arcsec; their correlation and the NVSS common fraction have uniform priors. The finite-reference uncertainty and target predictive scatter are both propagated, together with burst recovery errors and time interpolation. The quoted ellipse is a credible region containing 95 percent of the posterior-predictive draws; it is not an assumed Gaussian ellipse or necessarily the highest-density region.

This is an exploratory reanalysis, not a preregistered study. Method revisions and failed tests are retained in protocol.md; the broad prior was chosen conservatively after stress testing and then checked with a separate simulation seed.

The reference noise covariance is deliberately doubled after earlier held-out tests showed that a simple Gaussian approximation was too optimistic. A fresh test at distinct background positions recovered all 1400 injected sources, with 98.43 percent inside nominal 95 percent working-noise ellipses (Wilson interval 97.63–98.96 percent). These controls test the estimator and local noise, not unknown sky curvature. Source bias estimates use calibration injections only; validation samples do not enter the fit.

## Checks and limits

Coordinate signs, sky projection, subpixel response and Gaussian coefficient marginalization pass independent numerical checks. Fourier-shifted noiseless PSFs recover shifts to better than 2.7e-05 arcsec. Refined quadrature and a larger scatter integration domain leave the center and intervals stable. Separate-seed end-to-end simulations with actual reference geometry and fresh recovery errors are conservative in the tested planar scenarios under the adopted broad prior. A curved-field stress case confirms that the narrow 68 percent intervals should not be advertised as unconditional coverage.

The center is stable under prior changes, while the 95 percent tails depend materially on the weakly constrained extra scatter. The scale-10 prior is the conservative headline; scales 1 and 3, constant/north-only spatial models, all-NVSS references and a matched-epoch WSClean position comparison remain in sensitivity-summary.json. The simpler spatial models give narrower intervals but are not used to quote precision. The references lie south of Freya, so a locally planar field remains the principal physical assumption. Arbitrary curvature is not constrained by these six references. The result is suitable for quotation with that assumption and the stated interval meaning; it does not certify the raw data or all possible calibration models.

## Use and reproduce

Use manuscript-localization.tex and references.bib for the text and citations. publication-result.json contains machine-readable position, intervals and ellipse conventions. The executed freya_direct_localization.ipynb and its HTML export show the results and diagnostics. Scripts, images, catalogs, failed earlier attempts and validation outputs remain in this personal h23 directory. No manuscript content was changed.

Primary catalog references: [Condon et al. 1998, NVSS](https://www.cv.nrao.edu/nvss/) and [Petrov & Kovalev 2025, RFC release 2026c](https://astrogeo.org/sol/rfc/rfc_2026c/). The NVSS calibration terms 0.45/0.56 arcsec are from section 5.2.3; their regional correlation is modeled here rather than claimed to be measured by that paper.
