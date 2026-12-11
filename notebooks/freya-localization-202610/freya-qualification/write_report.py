from pathlib import Path
import json
import pandas as pd
assert json.loads(Path('image-processing-complete.json').read_text())['status']=='completed'
rows=[]
for tag in ['field','field-dirty','voltage','voltage-dirty','burstwide']:
 x=pd.read_csv(tag+'-measurements.csv');ok=x[x.status=='eligible']
 rows.append({'image':tag,'input_fits':str(x.image.iloc[0]),'eligible':len(ok),'calibration':int((ok.role=='calibration').sum()),'validation':int((ok.role=='validation').sum()),'largest_background_snr':float(x.snr.max()) if 'snr' in x else None})
summary={'status':'not manuscript-quotable','scientific_phase':'exploration','manuscript_changed':False,'new_total_uncertainty_accepted':False,'sample_counts':rows,'reason':'The frozen local-reference and transfer tests do not establish predictive astrometric uncertainty. Background scales, finite-sample scatter, imaging sensitivity and calibration transfer remain unresolved.'}
Path('qualification-summary.json').write_text(json.dumps(summary,indent=2))
table='| Image | Eligible | Calibration | Validation |\n|---|---:|---:|---:|\n'+'\n'.join('| {image} | {eligible} | {calibration} | {validation} |'.format(**r) for r in rows)
report="""# Freya / 230325aaag localization: qualification result

**No newly validated manuscript-quotable total uncertainty. No new total uncertainty is accepted; no manuscript content was changed.** The attempt produced new continuum and voltage images, a frozen local-reference test, and explicit negative evidence. Execution completion is not scientific acceptance.

## Scientific result

The earlier repaired six-reference model returned conditional sky-east/north errors of 0.365/0.373 arcsec. These remain diagnostics under an unvalidated source-error and spatial-transfer model. They are not defensible total localization uncertainties. Its RA-only versus two-coordinate spatial model changes the inferred correction by about 1.29 arcsec east and 0.38 arcsec north, already exceeding the nominal errors. Source-position estimators also disagree at the arcsecond level for several original references.

A separate local sample was fixed before inspecting the new image offsets: seven isolated NVSS catalog-unresolved sources, four calibration and three validation. No reference was removed for its astrometric residual. The following counts use the original peak/local-background threshold of 10 and the recorded interior-peak checks:

"""+table+"""

The local background includes sidelobes and confusion. Failure of this quality cut is not proof that a source is absent or a thermal detection-significance statement. Several field peaks coincide closely with catalog positions; the accompanying panels preserve the visual evidence. Conversely, a peak in the search window is not automatically a secure catalog association. Rejected-source offsets and nominal errors remain diagnostic and must not enter an accepted fit.

The five-minute field brackets the burst epoch; antenna geometry, frequency grid and calibration table agree. The extra field antenna is fully flagged. These facts support investigating transfer but do not measure a shared astrometric zero point between continuous and voltage processing. The frozen local sample provides one qualifying field source, no qualifying validation sources and no voltage counterpart passing the cut. It cannot estimate local predictive scatter.

An additional, separately documented pointing-centre sample recovered three strong paired controls. Their voltage-minus-field differences average -0.438 arcsec east and +0.103 arcsec north (unweighted descriptive means, not confidence bounds). Individual differences span -0.793 to +0.110 arcsec east and -0.137 to +0.337 arcsec north. Dirty/restored shifts for these three are at most 0.17 arcsec per coordinate. This supports approximate cross-processing agreement, rather than leaving transfer wholly untested. But these controls lie at declinations +71.04 to +72.68 degrees, south of Freya at +74.20 degrees. Their mean cannot establish the correction or predictive error at Freya. See bridge-protocol.md and bridge-comparison.json. No candidate was removed based on its offset.

Absolute voltage flux scaling was not verified; cross-image flux densities are not interpreted. Local image-background ratios are scale invariant. A reference-window displacement test also checks that the coherent field offsets are not imposed by the catalog-centered search window; it does not test absolute astrometric accuracy.

## Imaging and uncertainty limits

WSClean 2.6's automatic restoring Gaussian was inconsistent with its central point-spread response. A correction based only on that response was recorded before inspecting new offsets; automatic-beam products were retained. Dirty-image comparisons remain available. Both deconvolution logs and residuals must be considered: an iteration limit is not convergence, and voltage cleaning ended with a larger reported peak. Correcting the restoring beam alone does not repair a deconvolution failure.

The original recipe's catalog-flux-derived source errors were not validated against these images. Replacing them with residual-background errors does not solve this: the background is not pure thermal noise. Maximum-likelihood scatter from four sources is uncertain and can hit zero; restricted-likelihood sensitivity is provided only when sufficient sources qualify. Neither a zero estimate nor an asymptotic variance support limit establishes predictive coverage. No calibrated probability is assigned to the exploratory alarms.

## What is still needed

The next substantive step is stable point-source position fitting with demonstrated errors, followed by a justified transfer of the astrometric correction to the burst. A practical route is improved major-cycle imaging or visibility-domain source fitting of the retained data, using compact local references and accounting for source structure, catalog errors and spatial dependence. The three matched-processing controls now constrain transfer near the pointing centre. A local control near Freya, or a defensible spatial model with propagated extrapolation uncertainty, is still needed to support transfer to its direction. Existing data may yet suffice; this attempt does not establish that they cannot.

Only then should the burst centroid error, uncertainty in the fitted correction, predictive reference scatter and east/north covariance be propagated into a stated interval or ellipse. Validate that interpretation with independent controls or simulations matched to the observation. Simply quoting residual scatter or inflating the current number is not a calibrated confidence region. An explicitly model-conditioned result can be manuscript-usable if its assumptions are supported and its limitations are stated; universal coverage certification is not asserted as a prerequisite.

## Evidence and review

Executed review notebook: `freya_localization_qualification.ipynb`. Source panels: `field-sources.svg`, `voltage-sources.svg`, and dirty-image counterparts. Numerical evidence: `qualification-summary.json`, `local-validation.json`, `transfer-validation.json`, `variance-sensitivity.json`, and `rfc-audit.json`. Protocol, amendments, independent-review dispositions, input hashes, execution logs and reproduction commands are retained beside them. Earlier notebook and revision remain unchanged. All writes were in the owner's personal h23 directory; no raw-data trust certification is claimed.

NVSS units and catalog limitations: https://heasarc.gsfc.nasa.gov/W3Browse/all/nvss.html. RA errors are seconds of time, converted with 15 cos(dec) to sky arcseconds; Dec errors are arcseconds. Catalog provenance is retained in the frozen table. New artifacts use the unambiguous internal identifier 230325aaag; see the naming caveat in evidence-notes.md.
"""
Path('REPORT.md').write_text(report)
print(json.dumps(summary,indent=2))
