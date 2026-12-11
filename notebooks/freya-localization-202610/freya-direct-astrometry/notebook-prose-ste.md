# Freya: localization sanity checks
*230325aaag — 30 October 2026*

The source recipe for the DSA-110 localization analysis is `localize.ipynb`, in Vikram's directory on h23:

`/home/ubuntu/vikram/notebooks/localize.ipynb`

The saved copy of this recipe on h23 is:

`/media/ubuntu/ssd/jfaber/freya_localization/recipe/localize.ipynb`

The earlier Freya analysis applied this recipe and reported nominal uncertainties of approximately 0.4 arcsec. Its local notebook on jakob-mbp is:

`/Users/jakobfaber/Developer/repos/github.com/jakobtfaber/Faber2026/docs/rse/ops/freya_localization_uncertainty.ipynb`

The astrometric offsets change with time. The small number of reference sources also limits the estimate of spatial scatter. I recommend a larger uncertainty on the basis of these checks.

The adopted position is **05h52m45.43s, +74°12′00.37″ (ICRS)**. The **95% localization ellipse has semiaxes of 8.1″ and 5.8″, at 87° east of north**. The full axes are 16.2″ × 11.6″.

All six references are south of Freya. Thus, the spatial fit extrapolates to the burst position. This reference geometry gives no constraint on curvature. The prior for extra astrometric scatter affects the tails of the position distribution.

The tables and figures use the saved fits and recovery tests from h23.

The 68% intervals give the marginal limits about the adopted position. The percentages refer to enclosed probability for the fitted spatial and noise model.

The ellipse below contains 95.11% of the posterior samples after the outward adjustment of the semiaxes. The sample covariance gives the shape of the ellipse. The enclosed fraction sets its dimensions.

## Reference sources

The fits use six compact continuum sources in the voltage data. Four sources have unique counterparts in the Radio Fundamental Catalogue (RFC, release 2026c). Two sources use positions from the NRAO VLA Sky Survey (NVSS). The selection uses flux and morphology and keeps all six sources.

The fits use CASA dirty images centered on each source, with the related point-spread functions. Deconvolution did not give stable results in the earlier tests. The annular-background noise estimate also included sidelobes. Local source-recovery tests give the measurement covariance.

The offsets below give the values before the centroid-bias correction from the injections. Positive values put the measured source east or north of its catalog position.

## Reference epoch and astrometric drift

The references move approximately 2.6″ east between the first and second halves of the 1.9 s voltage capture. This shift at the reference declinations corresponds to approximately 2.3″ at Freya. CASA and WSClean show the shift. Thus, the astrometric correction uses measurements near the burst epoch.

The reference measurements use the first seven integrations. Their mean time is 01:43:14.035323 UTC on 2023 March 25. The burst mean is 01:43:14.066181 UTC. The separation is 0.030859 s. The stored visibility weights change the reference mean by less than a microsecond.

Linear interpolation across this interval gives the correction below. The calculation assumes a constant rate in RA angle and declination across the capture. It propagates the uncertainty in that rate. The physical cause of the drift is unknown. Faster variations are also unconstrained.

The offset equals the measured position minus the catalog position. The calculation adds the time term to the predicted offset. It then subtracts the total offset from the measured burst position.

## Error propagation

The model fits each component of the astrometric offset as a plane in the same tangent-plane coordinates: $a+b x+c y$. Marginalization of the plane coefficients propagates the uncertainty in the spatial fit. The prediction at Freya also includes extra spatial scatter.

The likelihood includes the recovery covariance and catalog covariance for each source. The NVSS errors include calibration terms of 0.45″ in RA and 0.56″ in Dec (Condon et al. 1998, §5.2.3). The two NVSS references share an unknown fraction of this contribution. This fraction has a uniform prior between zero and one. This prescription for regional correlation is a model assumption. 

The model treats the RFC catalog covariance independently.

The extra spatial scatter has a half-Student-$t$ prior in each coordinate, with three degrees of freedom and a scale of 10″. The correlation has a uniform prior. With six references, the broad scatter prior affects the tails. The table below includes narrower priors.

The calculation subtracts the mean recovery bias from each reference offset and propagates the uncertainty in that mean. It convolves the burst prediction with the measured burst recovery errors, which include their mean bias. It also includes the covariance from the time interpolation.

The file `protocol.md` records the earlier choices and checks that failed.

## Source-recovery checks

The tests inject point-source templates into nearby measured backgrounds and fit the injected sources. In the first held-out tests, approximately 89–93% of recoveries for some sources fell in their nominal 95% noise ellipses.

The next test multiplied the covariance by two and used new background positions. For the burst, the calculation multiplies the centered recovery errors by √2 and keeps their mean unchanged.

The new test has 200 injections in each reference image and 200 in the burst image. All 1,400 fits succeeded. Of these fits, 1,378 (98.43%) fell in the wider 95% noise ellipses. The position fit uses the calibration injections. The new set is for this check.

These tests measure centroid recovery and the local background for the point-source model. The plane and scatter model describes spatial variation in the astrometric field.

## Model dependence

The position changes by small amounts across the tested priors. The dimensions of the 95% region change more. Constant-offset and north-only models give smaller regions. Narrower scatter priors also give smaller regions. The adopted result uses the plane and the broad scatter prior.

The WSClean test changes the measured positions and keeps the uncertainty model fixed. The 68% entries below are half the interval widths. The model gives asymmetric intervals.

The simulations use the actual reference geometry and new recovery errors. With a 3″ scatter prior and 3″ injected spatial scatter, the nominal 95% region contained the true position in 93% of trials. The next simulations used the broader 10″ prior and a different seed. The table includes the two sets of results.

The broader prior gives conservative containment in the tested planar cases. Containment in the 68% region decreases substantially in the curved-field example. The 95% region contains the true position in this test. Containment for other curvature profiles is uncertain.

Each row has 600 trials. These simulations use coarser numerical integration than the adopted fit. The check of integration refinement uses the observed posterior.

## Result

The position and 95% ellipse below use the plane and broad scatter prior. The 68% intervals give the limits for each coordinate. The reference footprint and linear-drift assumption give the context for these uncertainties.

## Calculation notes

The numerical checks include coordinate signs, subpixel fitting and marginalization of the plane coefficients. A finer integration grid changes the position by less than 0.01″ and the 95% semimajor axis by approximately 0.1″. A different reviewer checked the signs, covariance terms and quoted intervals. The code and saved results agreed.

The directory on h23 is:

`/media/ubuntu/ssd/jfaber/freya_localization/direct-astrometry-20261030/`

The files below contain the calculation details:

- `reproduce.md`: commands.
- `infer_position.py`: statistical model.
- `publication-result.json`: quoted values.
- `provenance.json`: hashes of the inputs and scripts.
- `final-review.txt` and `review-disposition.md`: code inspection and its scope.

The catalog references are [Condon et al. (1998)](https://www.cv.nrao.edu/nvss/) and [Petrov & Kovalev (2025), RFC release 2026c](https://astrogeo.org/sol/rfc/rfc_2026c/). The file `references.bib` contains the BibTeX entries.