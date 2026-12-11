from pathlib import Path
import json,sys
import numpy as np
from astropy.io import fits
from astropy.modeling import models,fitting
from scipy.ndimage import label
sys.path.insert(0,str(Path('../revision-20261030').resolve()))
from localization import design,fit_scatter,prediction
D=Path('../230325aaag');cat=np.load(D/'rfc_idict.npz',allow_pickle=True)['idict'].item();audit=json.loads(Path('rfc-audit.json').read_text());rows=[]
for row in audit:
 name=row['name'];i=cat['jname'].index(name)
 psf=fits.getdata(D/'icrs_image'/(name+'-psf.fits')).squeeze();iy,ix=np.unravel_index(np.argmax(psf),psf.shape)
 cut=psf[iy-100:iy+101,ix-100:ix+101];yy,xx=np.mgrid[-100:101,-100:101];labels,_=label(cut>.4);mask=labels==labels[100,100]
 g=fitting.LevMarLSQFitter()(models.Gaussian2D(1,0,0,25,35,0),xx[mask],yy[mask],cut[mask])
 theta=g.theta.value;sx=abs(g.x_stddev.value);sy=abs(g.y_stddev.value)
 widths=2.35482*.3*np.sqrt([sx*sx*np.cos(theta)**2+sy*sy*np.sin(theta)**2,sx*sx*np.sin(theta)**2+sy*sy*np.cos(theta)**2])
 residual=fits.getdata(D/'icrs_image'/(name+'-residual.fits')).squeeze();yy,xx=np.indices(residual.shape);radius=np.hypot(xx-ix,yy-iy)
 bg=residual[(radius>300)&(radius<800)];rms=1.4826*np.median(np.abs(bg-np.median(bg)))
 amp=row['dirty'].get('amplitude',np.nan);snr=amp/rms;error=widths/(2*snr)
 rows.append({'name':name,'ra':cat['position'][i].icrs.ra.deg,'dec':cat['position'][i].icrs.dec.deg,'rms':rms,'amplitude':amp,'snr':snr,'beam_projected_arcsec':widths.tolist(),'background_position_scale_arcsec':error.tolist(),'old_error':.45*25/(1000*cat['flux'][i])})
 print(rows[-1],flush=True)
Path('rfc-noise.json').write_text(json.dumps({'status':'Background includes unremoved sidelobes and confusion; these scales are not measured thermal errors and cannot certify uncertainties.','rows':rows},indent=2))
used=['J0519+7133','J0501+7128','J0544+7132','J0636+7138','J0643+7236','J0622+7242']
results=[]
for names,label in [(used,'original-six'),(used+['J0606+7116'],'include-J0606')]:
 rr=[r for r in rows if r['name'] in names];aa=[next(a for a in audit if a['name']==r['name']) for r in rr]
 ra=np.array([r['ra'] for r in rr]);dec=np.array([r['dec'] for r in rr]);X=design(ra,dec,88.1875,74.20075)
 for estimator in ['dirty','image','psf_fit']:
  y=np.array([a[estimator]['offset'] for a in aa]);err=np.array([r['background_position_scale_arcsec'] for r in rr]);pp=[]
  for j in range(2):
   f=fit_scatter(X,y[:,j],err[:,j]);p=prediction(f,np.array([1.,0.]),[.17081749,.10648935][j]);p['intrinsic_sigma']=f['sigma'];pp.append(p)
  results.append({'sample':label,'estimator':estimator,'prediction':pp})
print(json.dumps(results,indent=2));Path('rfc-refit.json').write_text(json.dumps(results,indent=2))
