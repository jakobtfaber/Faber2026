from pathlib import Path
import nbformat as n
nb=n.v4.new_notebook()
cells=[]
def md(s): cells.append(n.v4.new_markdown_cell(s.strip()))
def code(s): cells.append(n.v4.new_code_cell(s.strip()))
md('''# Freya: corrected DSA-110 localization calculation

2026-10-30 · Exploratory, conditional on the calibration model. This revision supersedes the numerical claims in the original notebook; that notebook is retained unchanged.

The burst and calibrator peaks are transformed through their image world-coordinate systems. East-west offsets mean angular distance on the sky, approximately ΔRA cos(Dec), not a difference in the RA coordinate. The intrinsic-scatter likelihood now matches the source recipe: no artificial lower scatter bound. The uncertainty includes the estimated calibration correction's uncertainty. Results below are diagnostics, not a validated confidence region or a manuscript-ready localization.

Scientific policy: scientific-rigor-2026-10-24-v2. Choices here are posthoc after examining these data. Numerical controls test coordinate recovery, the zero-scatter limit, an analytic variance solution, and correction-uncertainty propagation. No empirical sky-coverage acceptance criterion has been established.
''')
code('''from pathlib import Path
import json, hashlib, platform, subprocess
import numpy as np
import scipy, astropy
import matplotlib.pyplot as plt
from astropy.io import fits
from astropy.coordinates import SkyCoord
import astropy.units as u
from localization import peak_position, design, fit_scatter, at_variance, prediction, bootstrap
D=Path('/media/ubuntu/ssd/jfaber/freya_localization/230325aaag')
SOURCE=Path('/media/ubuntu/data/localization_processing/230325aaag')
reference=SkyCoord('05h52m45s','+74d12m02.7s',unit=('hourangle','deg'))
print(subprocess.check_output(['/home/ubuntu/anaconda3/envs/casa38/bin/python3','test_localization.py'],text=True))
print('Python',platform.python_version(),'NumPy',np.__version__,'SciPy',scipy.__version__,'Astropy',astropy.__version__)
''')
md('''## 1. Burst position and thermal-noise approximation

Fit the brightest local spline peak using absolute pixel coordinates, including fractional reference pixels. The image projection supplies the correct coordinate conversion. FK5/J2000 image coordinates are transformed to ICRS; incidental equinox metadata is removed only after that physical transformation. Statistical covariance uses the projected restoring beam divided by twice the peak signal-to-noise ratio. This remains a high-signal approximation, not an empirical coverage result. The beam position angle is measured east of north. The statistical covariance is computed and printed, but only marginal variances are propagated; no calibrated two-dimensional ellipse is claimed.
''')
code('''from casatools import image as imtool
burst,burst_offset,amplitude,burst_pixel,burst_cut=peak_position(D/'img2/imgx_closeup.fits',reference,400)
ia=imtool(); ia.open(str(D/'img2/imgx.image'))
beam=ia.restoringbeam(); data=ia.getchunk().squeeze(); ia.close()
major=(beam['major']['value']*u.Unit(beam['major']['unit'])).to_value(u.arcsec)
minor=(beam['minor']['value']*u.Unit(beam['minor']['unit'])).to_value(u.arcsec)
pa=(beam['positionangle']['value']*u.Unit(beam['positionangle']['unit'])).to_value(u.rad)
mask=np.ones(data.shape,dtype=bool); pk=np.unravel_index(np.nanargmax(data),data.shape)
mask[max(0,pk[0]-100):pk[0]+100,max(0,pk[1]-100):pk[1]+100]=False
assert np.linalg.norm(np.array(pk)-np.array(burst_pixel)) < 1.5, 'Global CASA peak differs from fitted burst peak'
noise=data[mask]; rms=1.4826*np.nanmedian(np.abs(noise-np.nanmedian(noise)))
snr=np.nanmax(data)/rms
rotation=np.array([[np.sin(pa),np.cos(pa)],[np.cos(pa),-np.sin(pa)]])
stat_cov=rotation@np.diag(np.array([major,minor])**2)@rotation.T/(2*snr)**2
stat=np.sqrt(np.diag(stat_cov))
print('Uncorrected WCS peak:',burst.to_string('hmsdms',precision=6))
print('East, north offsets [arcsec]:',burst_offset)
print('Beam major/minor [arcsec], PA [deg]:',major,minor,np.rad2deg(pa))
print('Signal-to-noise:',snr,'Statistical east/north sigma [arcsec]:',stat)
print('Statistical covariance [arcsec squared]:',stat_cov)
print('Standard-deviation noise sensitivity:',stat*rms**-1*np.nanstd(noise))
fig,ax=plt.subplots(figsize=(5,4)); ax.imshow(burst_cut,origin='lower',cmap='viridis'); ax.set(xlabel='Pixel x in cutout',ylabel='Pixel y in cutout'); plt.show()
''')
md('''## 2. Calibrator extraction and selection audit

Preserve the original six-source sample for the primary comparison; do not silently tune rejection after inspecting results. Show all eight available images, including both excluded sources, and repeat the fit with the nearer excluded source included. Two of ten catalog entries have no image. The original recipe's catalog-flux error formula is retained only as an assumption; half/double-error sensitivity is evaluated below. Dirty-image beam metadata alone does not validate those astrometric errors or source identity.
''')
code('''catalog=np.load(D/'rfc_idict.npz',allow_pickle=True)['idict'].item()
keep={'J0519+7133','J0501+7128','J0544+7132','J0636+7138','J0643+7236','J0622+7242'}
rows=[]; images=[]
for i,name in enumerate(catalog['jname']):
    path=D/'icrs_image'/(name+'-dirty.fits')
    if not path.exists():
        print(name,'NO IMAGE'); continue
    c=catalog['position'][i].icrs
    try:
        pos,offset,amp,pixel,cut=peak_position(path,c,300)
    except RuntimeError as exc:
        if name in keep:
            raise
        print(name,'EXCLUDED INVALID PEAK:',str(exc))
        with fits.open(path) as hd:
            from astropy.wcs import WCS
            px,py=WCS(hd[0].header).celestial.world_to_pixel(c)
            ix,iy=int(np.floor(px)),int(np.floor(py))
            cut=hd[0].data.squeeze()[iy-150:iy+150,ix-150:ix+150].copy()
        images.append((name+' (invalid peak)',cut))
        continue
    row={'name':name,'ra':c.ra.deg,'dec':c.dec.deg,'east':offset[0],'north':offset[1],
         'flux':float(catalog['flux'][i]),'amplitude':amp,'used':name in keep}
    rows.append(row); images.append((name,cut))
    print(name,'used' if row['used'] else 'excluded', 'east/north',offset,'radius',np.linalg.norm(offset))
fig,axes=plt.subplots(2,4,figsize=(14,7))
for ax,(name,cut) in zip(axes.flat,images):
    ax.imshow(cut,origin='lower'); ax.set_title(name); ax.set_xlabel('Pixel x'); ax.set_ylabel('Pixel y')
plt.tight_layout(); plt.show()
selected=[r for r in rows if r['used']]
ra=np.array([r['ra'] for r in selected]); dec=np.array([r['dec'] for r in selected])
Y=np.array([[r['east'],r['north']] for r in selected])
err=np.array([.45*25/(1000*r['flux']) for r in selected])
X=design(ra,dec,reference.ra.deg,reference.dec.deg)
target=np.array([1.,0.])
print('Catalog-error assumption [arcsec]:',err)
print('Calibrator declination range:',dec.min(),dec.max(),'target:',reference.dec.deg)
fig,ax=plt.subplots(); ax.scatter(ra,dec,label='Calibrators'); ax.scatter(reference.ra.deg,reference.dec.deg,marker='*',s=150,label='Freya'); ax.set(xlabel='RA [deg]',ylabel='Dec [deg]'); ax.legend(); plt.show()
''')
md('''## 3. Corrected position and conditional uncertainties

For each axis, offset = intercept + slope × (RA − target RA) + independent Gaussian scatter. At fixed intrinsic variance, solve the line by weighted least squares; optimize variance in one dimension, explicitly allowing zero. This reproduces the source recipe's likelihood rather than its unused prior. The corrected burst is obtained with spherical offsets.

The total marginal variance is burst statistical variance + intrinsic variance + variance of the fitted correction. The last term is evaluated at the fitted intrinsic variance; it does not integrate over scatter uncertainty. Marginal east/north errors do not define a calibrated two-dimensional confidence ellipse: cross-axis calibration correlation remains unmodeled. The bootstrap below displays parameter-estimation sensitivity under the assumed model, not validated coverage.
''')
code('''fits_axis=[fit_scatter(X,Y[:,j],err) for j in range(2)]
pred=[prediction(fits_axis[j],target,stat[j]) for j in range(2)]
correction=np.array([p['correction'] for p in pred])
corrected=burst.spherical_offsets_by(-correction[0]*u.arcsec,-correction[1]*u.arcsec)
summary={'status':'exploratory; model conditional; not coverage validated',
         'position_deg':[corrected.ra.deg,corrected.dec.deg],
         'position_hmsdms':corrected.to_string('hmsdms',precision=6),
         'axes':'east (approximately RA*cos(dec)), north',
         'statistical_sigma_arcsec':stat.tolist(),
         'statistical_covariance_arcsec2':stat_cov.tolist(),
         'intrinsic_sigma_arcsec':[f['sigma'] for f in fits_axis],
         'prediction':pred}
print(json.dumps(summary,indent=2))
print('Equivalent RA-coordinate sigma [arcsec of RA angle]:',pred[0]['conditional_total_sigma']/np.cos(corrected.dec.radian))
print('Corrected calibration residual correlation (diagnostic only):',np.corrcoef(fits_axis[0]['residual'],fits_axis[1]['residual'])[0,1])
fig,axes=plt.subplots(1,2,figsize=(10,4))
for j,ax in enumerate(axes):
    ax.errorbar(ra,Y[:,j],yerr=err,fmt='o')
    xx=np.linspace(ra.min(),ra.max(),100)
    ax.plot(xx,fits_axis[j]['beta'][0]+fits_axis[j]['beta'][1]*(xx-reference.ra.deg))
    ax.axvline(reference.ra.deg,color='gray'); ax.set(xlabel='RA [deg]',ylabel=['East offset [arcsec]','North offset [arcsec]'][j])
plt.tight_layout(); plt.show()
''')
md('''## 4. Variance profile and the original optimizer failure

Profiles re-fit the line at each scatter value. Plotted likelihood differences are diagnostics, not significance levels. The original notebook returned failure for both axes and introduced a lower bound of exp(−1) arcsec. The original recipe calls the unbounded likelihood despite separately defining a prior. A hard bound must never be mistaken for measured scatter.
''')
code('''print(Path('original_fit_review.txt').read_text().split('OPTIMIZER',1)[1].split('HEADER',1)[0])
sigmas=np.linspace(0,1,201)
fig,axes=plt.subplots(1,2,figsize=(10,4))
for j,ax in enumerate(axes):
    values=np.array([at_variance(X,Y[:,j],err,s*s)[0] for s in sigmas])
    ax.plot(sigmas,values-fits_axis[j]['nll']); ax.axvline(np.exp(-1),color='red',ls='--',label='Removed artificial floor')
    ax.set(xlabel='Intrinsic sigma [arcsec]',ylabel='Negative log likelihood minus minimum',ylim=(0,8)); ax.legend()
plt.tight_layout(); plt.show()
''')
md('''## 5. Calibration-model and selection sensitivity

These are posthoc stress tests, not independent validation. Constant, RA-linear, and RA/Dec-plane models reveal dependence on spatial assumptions. The plane fits three mean coefficients to six sources, leaving only three residual degrees of freedom. A plane extrapolates beyond the calibrators' declination range; its uncertainty and position must not be selected merely for being smaller. Leave-one-out predictions hold out each source from the fit, but all sources have already influenced analysis choices. Include J0606+7116 as a separate source-selection sensitivity, not as a newly accepted calibrator.
''')
code('''sensitivity=[]
def evaluate(label,rr,model='ra',error_scale=1.):
    ar=np.array([r['ra'] for r in rr]); dd=np.array([r['dec'] for r in rr])
    yy=np.array([[r['east'],r['north']] for r in rr]); ee=np.array([.45*25/(1000*r['flux']) for r in rr])*error_scale
    xx=design(ar,dd,reference.ra.deg,reference.dec.deg,model)
    tt=np.zeros(xx.shape[1]); tt[0]=1
    pp=[prediction(fit_scatter(xx,yy[:,j],ee),tt,stat[j]) for j in range(2)]
    out={'case':label,'correction':[p['correction'] for p in pp], 'conditional_sigma':[p['conditional_total_sigma'] for p in pp]}
    sensitivity.append(out); print(out)
for model in ['constant','ra','plane']: evaluate(model,selected,model)
for scale in [.5,2]: evaluate('catalog errors x '+str(scale),selected,error_scale=scale)
evaluate('include previously excluded J0606+7116',[r for r in rows if r['used'] or r['name']=='J0606+7116'])
loo=[]
for i,r in enumerate(selected):
    mask=np.arange(len(selected))!=i
    residual=[]; z=[]
    for j in range(2):
        f=fit_scatter(X[mask],Y[mask,j],err[mask]); p=prediction(f,X[i],err[i])
        residual.append(Y[i,j]-p['correction']); z.append(residual[-1]/p['conditional_total_sigma'])
    loo.append({'held_out':r['name'],'residual':residual,'standardized_residual':z})
    evaluate('omit '+r['name'],[q for k,q in enumerate(selected) if k!=i])
print('Leave-one-out residuals:',json.dumps(loo,indent=2))
summary['sensitivity']=sensitivity; summary['leave_one_out']=loo
''')
md('''## 6. Finite-sample parameter sensitivity

Generate 500 synthetic calibrator datasets at the fitted parameters, with the same source positions and quoted errors; refit each. Report the 16th, 50th, and 84th percentiles of correction, intrinsic sigma, and conditional total sigma. These percentiles describe this plug-in simulation only. They are not posterior intervals, confidence bounds, or a calibrated prediction region. In particular, six-source variance estimates can be biased low; the simulation does not repair a misspecified spatial model or selection rule.
''')
code('''boot_summary=[]
fig,axes=plt.subplots(1,2,figsize=(10,4))
for j in range(2):
    draws=bootstrap(X,Y[:,j],err,target,stat[j],count=500,seed=230325+j)
    q=np.percentile(draws,[16,50,84],axis=0)
    boot_summary.append(q.tolist())
    print(['East','North'][j],'rows 16/50/84 percentiles; columns correction/intrinsic sigma/conditional total sigma:',q)
    axes[j].hist(draws[:,1],bins=25); axes[j].axvline(fits_axis[j]['sigma'],color='red'); axes[j].set(xlabel='Intrinsic sigma [arcsec]',ylabel='Synthetic datasets')
plt.tight_layout(); plt.show()
summary['parametric_bootstrap_percentiles']=boot_summary
''')
md('''## 7. Input identity and retained limits

Hashes below bind the derived FITS images, catalog, CASA image files, recipe, and implementation. Where the corresponding source file exists, compare its bytes with the working copy. Generated FITS exports may have no source counterpart: no historical identity is inferred from their paths. Check exported burst pixels against the CASA image used for beam and noise. This does not certify raw-voltage provenance, calibration transfer, source morphology, or absolute astrometric accuracy.

Remaining scientific limits: six selected calibrators; target outside their declination range; catalog-flux errors lack empirical validation; exclusion depends on measured offsets; separate axis fits omit calibration cross-covariance; thermal-noise approximation and model-dependent scatter have not been calibrated for coverage. All exposed data remain exploratory. No manuscript update is made.
''')
code('''with fits.open(D/'img2/imgx_closeup.fits') as hd:
    exported=hd[0].data.squeeze()
assert exported.shape==data.T.shape and np.allclose(exported,data.T,equal_nan=True)
print('PASS: exported burst pixels match CASA pixels after axis transpose')
def sha(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()
paths=[D/'rfc_idict.npz',D/'img2/imgx_closeup.fits']+sorted((D/'icrs_image').glob('*-dirty.fits'))
paths+=sorted(p for p in (D/'img2/imgx.image').rglob('*') if p.is_file() and p.name!='table.lock')
manifest=[]
for p in paths:
    h=sha(p); src=SOURCE/p.relative_to(D)
    match=(sha(src)==h) if src.is_file() else None
    manifest.append({'path':str(p),'sha256':h,'source_match':match})
    if match is False: raise ValueError('Input source/copy mismatch: '+str(p))
for p in [Path('localization.py'),Path('test_localization.py'),Path('build_revised_nb.py'),Path('original_recipe.ipynb')]:
    manifest.append({'path':str(p.resolve()),'sha256':sha(p)})
Path('inputs.json').write_text(json.dumps(manifest,indent=2))
Path('results.json').write_text(json.dumps(summary,indent=2))
print('Saved results.json and inputs.json; source comparisons:',[m.get('source_match') for m in manifest])
''')
md("""## Conclusion: implementation corrected; localization uncertainty remains unvalidated

The RA-linear model gives a conditional position and marginal uncertainties. These are not approved final errors: source-selection and spatial-model sensitivities exceed the precision of the primary fit. The next scientific requirement is independently justified calibrator membership and calibration transfer at Freya's declination, followed by coverage validation. An owner choice among arbitrary scatter conventions cannot replace these checks. No manuscript changes are made.
""")
code("""plane=next(s for s in sensitivity if s['case']=='plane')
shift=np.array(plane['correction'])-correction
max_z=np.max(np.abs([r['standardized_residual'] for r in loo]),axis=0)
print('Conditional ICRS position:',summary['position_hmsdms'])
print('Conditional east/north sigma [arcsec]:',[p['conditional_total_sigma'] for p in pred])
print('Plane minus RA-linear correction [arcsec]:',shift)
print('Largest absolute leave-one-out standardized residual, east/north:',max_z)
print('NOT VETTED FOR MANUSCRIPT: spatial-transfer and selection sensitivity unresolved.')
""")
nb.cells=cells
nb.metadata.kernelspec={'display_name':'Python 3','language':'python','name':'python3'}
n.write(nb,'freya_localization_revised.ipynb')
