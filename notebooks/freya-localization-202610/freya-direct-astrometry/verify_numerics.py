from pathlib import Path
import json,numpy as np
from scipy.ndimage import fourier_shift
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
import astropy.units as u
from psf_model import PSFFitter
from infer_position import project
out={};rng=np.random.default_rng(73191)
# Independent whitened-QR check of the marginalized Gaussian coefficient calculation.
X=np.c_[np.ones(6),rng.normal(size=(6,2))];Z=np.zeros((12,6))
for i in range(6):Z[2*i,:3]=X[i];Z[2*i+1,3:]=X[i]
B=rng.normal(size=(12,12));V=B@B.T+np.eye(12);Y=rng.normal(size=12);W=np.linalg.inv(V);A=Z.T@W@Z;b=Z.T@W@Y;beta=np.linalg.solve(A,b);chi=Y@W@Y-b@beta
L=np.linalg.cholesky(V);z=np.linalg.solve(L,Z);y=np.linalg.solve(L,Y);Q,R=np.linalg.qr(z,mode='complete');beta2=np.linalg.solve(R[:6],(Q.T@y)[:6]);chi2=np.sum((Q.T@y)[6:]**2);ldv2=2*np.log(np.diag(L)).sum();lda2=2*np.log(abs(np.diag(R[:6]))).sum()
assert np.max(abs(beta-beta2))<1e-10 and abs(chi-chi2)<1e-10
assert abs(np.linalg.slogdet(V)[1]-ldv2)<1e-10 and abs(np.linalg.slogdet(A)[1]-lda2)<1e-10
out['whitened_qr_marginal_likelihood']='passed'
# Independent Fourier-shifted PSFs, rather than the fitter interpolator used for injection.
with fits.open('local-burst-psf.fits') as hd:psf=hd[0].data.squeeze()[::2,::2].copy()
fitter=PSFFitter(psf,2.);cy,cx=np.unravel_index(np.argmax(psf),psf.shape);ft=np.fft.fftn(psf);errors=[]
for dx in [-.4,0,.4]:
 for dy in [-.4,0,.4]:
  shifted=np.fft.ifftn(fourier_shift(ft,[dy,dx])).real;cut,_,_=fitter.cut(shifted,cx,cy);fit=fitter.fit(cut);assert fit['success'] and not fit['boundary'];errors.append([2*(fit['dx']-dx),2*(fit['dy']-dy)])
out['fourier_shift_recovery_max_abs_arcsec']=float(np.max(np.abs(errors)));assert out['fourier_shift_recovery_max_abs_arcsec']<.02
# Astrometric sign and factor-of-two sampling checked against actual WCS coordinates.
with fits.open('local-burst-image.fits') as hd:w=WCS(hd[0].header).celestial
ref=SkyCoord(88.1875*u.deg,74.20075*u.deg);truth=ref.spherical_offsets_by(.7*u.arcsec,-.5*u.arcsec);rx,ry=w.world_to_pixel(ref);tx,ty=w.world_to_pixel(truth);rx/=2;ry/=2;tx/=2;ty/=2
ix,iy=round(float(rx)),round(float(ry));data=fitter.template(float(tx-ix),float(ty-iy),fitter.gx,fitter.gy);fit=fitter.fit(data,float(rx-ix),float(ry-iy));pos=SkyCoord(w.pixel_to_world(2*(rx+fit['dx']),2*(ry+fit['dy'])).icrs.frame);e,n=ref.spherical_offsets_to(pos);out['signed_recovered_offset_arcsec']=[e.arcsec,n.arcsec];assert np.max(np.abs(np.array([e.arcsec,n.arcsec])-[.7,-.5]))<.002
# The two independent source-fit implementations agree on the same image.
a=json.loads(Path('source-fits.json').read_text());b=json.loads(Path('full-source-fits.json').read_text());diff=np.array([r['offset_arcsec'] for r in a])-np.array([r['offset_arcsec'] for r in b]);out['implementation_parity_max_arcsec']=float(np.max(abs(diff)));assert np.max(abs(diff))<1e-6
out['status']='numerical and coordinate checks passed; not a sky-model acceptance claim'
Path('numerical-verification.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
