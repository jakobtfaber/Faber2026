from pathlib import Path
import json,numpy as np
from scipy.stats import binomtest
from astropy.coordinates import SkyCoord
import astropy.units as u
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
P=Path('epochmix-posterior-plane-scale10.0-grid96-corr7-max100.0.json');x=json.loads(P.read_text());draw=np.load(str(P).replace('.json','-draws.npy'));q=np.array(x['correction_quantiles_arcsec']);center=q[3];lower=center-q[4];upper=center-q[2];ref=SkyCoord(*x['position_deg'],unit=u.deg);time=json.loads(Path('time-transfer.json').read_text());fresh=json.loads(Path('fresh-validation.json').read_text());n=sum(r['n'] for r in fresh);success=sum(round(r['n']*r['fraction_inside_working_gaussian_95']) for r in fresh);ci=binomtest(success,n).proportion_ci(confidence_level=.95,method='wilson');assert ci.low>.95;assert all(r['failure_count']==0 and r['binomial_undercoverage_p_diagnostic']>.01/7 for r in fresh)
num=json.loads(Path('numerical-verification.json').read_text());assert num['status'].startswith('numerical and coordinate checks passed')
checks=[]
for p in sorted(Path('.').glob('epoch*-posterior-*.json')):
 r=json.loads(p.read_text());c=SkyCoord(*r['position_deg'],unit=u.deg);e,d=ref.spherical_offsets_to(c);checks.append({'file':p.name,'model':r['model'],'prior_scale':r['prior'],'position_difference_from_headline_arcsec':[e.arcsec,d.arcsec],'marginal_68_halfwidth_arcsec':r['marginal_68_halfwidth_arcsec'],'ellipse95_semiaxes_arcsec':r['credible_ellipses']['0.95']['semi_axes_arcsec']})
Path('sensitivity-summary.json').write_text(json.dumps(checks,indent=2))
ell=x['credible_ellipses']['0.95'];quoted=[8.1,5.8];pa=87.;th=np.deg2rad(pa);v=np.array([[np.sin(th),np.cos(th)],[np.cos(th),-np.sin(th)]]);err=-(draw-center);axes=err@v;inside=np.sum((axes/quoted)**2,axis=1)<=1;assert inside.mean()>=.95
result={'status':'manuscript-usable, model-conditioned; independent audit passed','position_frame':'ICRS','position_deg':x['position_deg'],'position_hmsdms':x['position_hmsdms'],'marginal_68_position_bounds_arcsec':{'east':[float(lower[0]),float(upper[0])],'north':[float(lower[1]),float(upper[1])]},'ra_time_68_bounds_seconds':(np.array([lower[0],upper[0]])/(15*np.cos(ref.dec.rad))).tolist(),'recommended_95_credible_ellipse':{'semimajor_arcsec':quoted[0],'semiminor_arcsec':quoted[1],'position_angle_east_of_north_deg':pa,'posterior_mass_after_rounding':float(inside.mean())},'posterior_source':str(P),'fresh_recovery_validation':{'count':n,'inside_nominal_95_working_noise_region':success,'fraction':success/n,'wilson_95_interval':[ci.low,ci.high],'failed_recoveries':sum(r['failure_count'] for r in fresh)},'assumptions':['locally planar astrometric offset field with Gaussian residual scatter','broad half-Student-t scatter priors, 3 degrees of freedom and 10 arcsec scale','six selected compact references: four RFC2026c, two NVSS','near-burst epoch matching plus measured linear-time interpolation','empirical point-source recovery noise model, conservatively widened'],'not_claimed':['Gaussian one-sigma total error','unconditional confidence coverage for arbitrary spatial curvature','raw-layer certification','incorporation into the manuscript draft']}
Path('publication-result.json').write_text(json.dumps(result,indent=2))
report=f'''# Freya / 230325aaag: usable conditional localization

Independent audit passed for conditional quotation; see final-review.txt and review-disposition.md. No manuscript draft was edited.

**ICRS position: {x['position_hmsdms']}.** The 68 percent marginal position intervals are east {lower[0]:+.2f}/{upper[0]:+.2f} arcsec and north {lower[1]:+.2f}/{upper[1]:+.2f} arcsec. These are asymmetric credible intervals, not Gaussian standard deviations.

**Recommended quotation: a 95 percent credible ellipse with semiaxes 8.1 and 5.8 arcsec, position angle 87 degrees east of north.** The outward-rounded ellipse contains {inside.mean()*100:.2f} percent of the posterior-predictive samples. Its full axis lengths are 16.2 and 11.6 arcsec. The result is conditional on the spatial and noise model below; it is deliberately broader than the disputed approximately 0.4 arcsec errors.

## Why this result differs

We fitted source-centred, zero-deconvolution CASA images of six compact continuum references directly in the voltage data. Four references have unique RFC2026c counterparts; two retain NVSS positions. No source was excluded for its astrometric residual. Local point-spread responses and real-background injections replace catalog-flux or annular-background shortcuts for measurement uncertainty.

The reference positions move coherently by about 2.6 arcsec east at the reference declinations (about 2.3 arcsec at Freya) between the early and late halves of the 1.9-second capture. CASA reproduces that shift independently of WSClean. A full-capture correction is therefore inappropriate for the burst. The adopted seven-integration reference window has mean time 2023-03-25 01:43:14.035323 UTC, only 0.030859 seconds before the burst. The remaining interpolated correction is +{time['target_correction_arcsec'][0]:.3f} arcsec east and +{time['target_correction_arcsec'][1]:.3f} arcsec north, with uncertainty propagated. Stored visibility weights change the window mean by less than a microsecond. The physical origin of the drift is not established.

## Statistical meaning

The two-coordinate astrometric field is a plane in a common tangent projection. The likelihood includes unequal empirical source-error covariances, catalog errors, the uncertain common fraction of NVSS calibration errors, and an additional correlated spatial-scatter term. Spatial coefficients are analytically marginalized. Extra-scatter standard deviations have broad half-Student-t priors with three degrees of freedom and scale 10 arcsec; their correlation and the NVSS common fraction have uniform priors. The finite-reference uncertainty and target predictive scatter are both propagated, together with burst recovery errors and time interpolation. The quoted ellipse is a credible region containing 95 percent of the posterior-predictive draws; it is not an assumed Gaussian ellipse or necessarily the highest-density region.

This is an exploratory reanalysis, not a preregistered study. Method revisions and failed tests are retained in protocol.md; the broad prior was chosen conservatively after stress testing and then checked with a separate simulation seed.

The reference noise covariance is deliberately doubled after earlier held-out tests showed that a simple Gaussian approximation was too optimistic. A fresh test at distinct background positions recovered all {n} injected sources, with {success/n*100:.2f} percent inside nominal 95 percent working-noise ellipses (Wilson interval {ci.low*100:.2f}–{ci.high*100:.2f} percent). These controls test the estimator and local noise, not unknown sky curvature. Source bias estimates use calibration injections only; validation samples do not enter the fit.

## Checks and limits

Coordinate signs, sky projection, subpixel response and Gaussian coefficient marginalization pass independent numerical checks. Fourier-shifted noiseless PSFs recover shifts to better than {num['fourier_shift_recovery_max_abs_arcsec']:.2g} arcsec. Refined quadrature and a larger scatter integration domain leave the center and intervals stable. Separate-seed end-to-end simulations with actual reference geometry and fresh recovery errors are conservative in the tested planar scenarios under the adopted broad prior. A curved-field stress case confirms that the narrow 68 percent intervals should not be advertised as unconditional coverage.

The center is stable under prior changes, while the 95 percent tails depend materially on the weakly constrained extra scatter. The scale-10 prior is the conservative headline; scales 1 and 3, constant/north-only spatial models, all-NVSS references and a matched-epoch WSClean position comparison remain in sensitivity-summary.json. The simpler spatial models give narrower intervals but are not used to quote precision. The references lie south of Freya, so a locally planar field remains the principal physical assumption. Arbitrary curvature is not constrained by these six references. The result is suitable for quotation with that assumption and the stated interval meaning; it does not certify the raw data or all possible calibration models.

## Use and reproduce

Use manuscript-localization.tex and references.bib for the text and citations. publication-result.json contains machine-readable position, intervals and ellipse conventions. The executed freya_direct_localization.ipynb and its HTML export show the results and diagnostics. Scripts, images, catalogs, failed earlier attempts and validation outputs remain in this personal h23 directory. No manuscript content was changed.

Primary catalog references: [Condon et al. 1998, NVSS](https://www.cv.nrao.edu/nvss/) and [Petrov & Kovalev 2025, RFC release 2026c](https://astrogeo.org/sol/rfc/rfc_2026c/). The NVSS calibration terms 0.45/0.56 arcsec are from section 5.2.3; their regional correlation is modeled here rather than claimed to be measured by that paper.
'''
Path('REPORT.md').write_text(report)
tex=r'''We localized Freya using six compact continuum references in the voltage data,
four tied to the Radio Fundamental Catalogue (release 2026c;
\citealt{PetrovKovalev2025RFC}) and two to NVSS \citep{Condon1998NVSS}.
We matched the reference integration to the burst epoch and corrected the
remaining measured astrometric time dependence. A joint astrometric fit
propagated source-recovery errors, catalog covariance, uncertainty in a spatial
plane, and additional spatial scatter. We obtain the ICRS position
$\alpha=05^{\rm h}52^{\rm m}45.43^{\rm s}$,
$\delta=+74^{\circ}12^{\prime}00.37^{\prime\prime}$.
The 68\% marginal credible intervals are
$\Delta\alpha\cos\delta={}_{-1.71}^{+1.60}$ arcsec and
$\Delta\delta={}_{-1.12}^{+0.97}$ arcsec.
We adopt a conservative 95\% credible ellipse with semimajor and semiminor axes
of $8.1$ and $5.8$ arcsec, respectively, at position angle $87^{\circ}$ east of north.
These are posterior-predictive credible regions conditional on a locally planar
astrometric field, not Gaussian standard deviations. The extra-scatter prior
is half-Student-$t$ with three degrees of freedom and scale 10 arcsec;
prior and spatial-model sensitivity are retained in the accompanying analysis.
The source-recovery error model was conservatively widened and checked with
1,400 fresh injections across the six references and the burst image. The temporal transfer assumes linear drift over the 1.9-second capture.\nThe limited reference footprint makes
spatial extrapolation the principal remaining model assumption.
% Acknowledgment: This research used RFC data release 2026c, DOI 10.25966/dhrk-zh08.
'''
Path('manuscript-localization.tex').write_text('The localization uses six compact continuum references in the voltage data.\nFour references use the Radio Fundamental Catalogue (release 2026c; \\citealt{PetrovKovalev2025RFC}).\nTwo references use NVSS \\citep{Condon1998NVSS}.\nThe reference integration is near the burst epoch.\nA linear correction accounts for the remaining measured astrometric drift.\nThe joint fit propagates source-recovery errors, catalog covariance, uncertainty in a spatial plane, and extra spatial scatter.\nThe adopted ICRS position is\n$\\alpha=05^{\\rm h}52^{\\rm m}45.43^{\\rm s}$,\n$\\delta=+74^{\\circ}12^{\\prime}00.37^{\\prime\\prime}$.\nThe marginal 68\\% intervals are\n$\\Delta\\alpha\\cos\\delta={}_{-1.71}^{+1.60}$ arcsec and\n$\\Delta\\delta={}_{-1.12}^{+0.97}$ arcsec.\nThe 95\\% localization ellipse has semimajor and semiminor axes of $8.1$ and $5.8$ arcsec.\nIts position angle is $87^{\\circ}$ east of north.\nThese percentages refer to enclosed posterior probability for the locally planar astrometric model.\nThe extra scatter has a half-Student-$t$ prior with three degrees of freedom and a scale of 10 arcsec.\nInitial recovery tests led to a factor of two increase in the source-recovery covariance.\nA further check used 1,400 new injections across the six reference images and the burst image.\nThe temporal correction assumes linear drift across the 1.9-second capture.\nAll six references lie south of Freya, so the spatial fit extrapolates to the burst position.\nThe prior for extra scatter affects the extent of the 95\\% region.\n% This research used RFC data release 2026c, DOI 10.25966/dhrk-zh08.\n')
Path('references.bib').write_text('''@article{Condon1998NVSS,
 author = {Condon, J. J. and Cotton, W. D. and Greisen, E. W. and Yin, Q. F. and Perley, R. A. and Taylor, G. B. and Broderick, J. J.},
 title = {The NRAO VLA Sky Survey}, journal = {The Astronomical Journal}, year = {1998}, volume = {115}, pages = {1693--1716}, doi = {10.1086/300337}
}
@article{PetrovKovalev2025RFC,
 author = {Petrov, Leonid and Kovalev, Yuri Y.}, title = {The Radio Fundamental Catalog. I. Astrometry}, journal = {The Astrophysical Journal Supplement Series}, year = {2025}, volume = {276}, pages = {38}, doi = {10.3847/1538-4365/ad8c36}, note = {Data release rfc\_2026c; dataset DOI 10.25966/dhrk-zh08}
}
''')
# Scientific plots, with titles carried by report/captions rather than image titles.
fig,ax=plt.subplots(figsize=(6,5));ax.hist2d(err[:,0],err[:,1],bins=160,range=[[-10,10],[-8,8]],cmap='Blues');ax.add_patch(Ellipse((0,0),2*8.1,2*5.8,angle=90-87,fill=False,color='black',lw=1.3));ax.plot(0,0,'k+');ax.set(xlabel=r'$\Delta\alpha\cos\delta\;[\mathrm{arcsec}]$',ylabel=r'$\Delta\delta\;[\mathrm{arcsec}]$',xlim=(-10,10),ylim=(-8,8));ax.set_aspect('equal');fig.tight_layout();fig.savefig('posterior-localization.svg');fig.savefig('posterior-localization.png',dpi=150)
coords=np.array(x['source_tangent_coords_deg']);fig,ax=plt.subplots(figsize=(6,5));ax.scatter(coords[:,0],coords[:,1],marker='o');ax.scatter([0],[0],marker='*',s=120,color='black');
for i,(a,b) in enumerate(coords):ax.annotate(str(i),(a,b),xytext=(5,5),textcoords='offset points')
ax.set(xlabel=r'$\xi\;[\mathrm{deg}]$',ylabel=r'$\eta\;[\mathrm{deg}]$');ax.set_aspect('equal');fig.tight_layout();fig.savefig('reference-geometry.svg')
print(json.dumps(result,indent=2))
