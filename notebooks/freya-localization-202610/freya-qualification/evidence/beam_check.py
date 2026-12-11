from pathlib import Path
import json
import numpy as np
from astropy.io import fits
from astropy.modeling import models,fitting
from scipy.ndimage import label
out=[]
for tag in ['field-wide','voltage-wide']:
 with fits.open(tag+'-psf.fits') as h:
  a=h[0].data.squeeze();header=h[0].header
  iy,ix=np.unravel_index(np.argmax(a),a.shape)
  cut=a[iy-30:iy+31,ix-30:ix+31].copy()
 yy,xx=np.mgrid[-30:31,-30:31];labels,_=label(cut>.4*cut.max());mask=labels==labels[30,30]
 fitter=fitting.LevMarLSQFitter();g=fitter(models.Gaussian2D(1,0,0,3,2,0),xx[mask],yy[mask],cut[mask])
 theta=g.theta.value;sx=abs(g.x_stddev.value);sy=abs(g.y_stddev.value);scale=abs(header['CDELT2'])*3600
 widths=2.35482*scale*np.sqrt([sx*sx*np.cos(theta)**2+sy*sy*np.sin(theta)**2,sx*sx*np.sin(theta)**2+sy*sy*np.cos(theta)**2])
 out.append({'image':tag,'header_beam_arcsec':[header['BMAJ']*3600,header['BMIN']*3600],'header_pa_deg':header['BPA'],'central_connected_gaussian_projected_xy_arcsec':widths.tolist(),'central_beam_shape_arcsec_deg':[2.35482*scale*max(sx,sy),2.35482*scale*min(sx,sy),float(np.rad2deg(np.arctan2(-np.cos(theta if sx>=sy else theta+np.pi/2),np.sin(theta if sx>=sy else theta+np.pi/2))))], 'fit_status':int(fitter.fit_info['ierr']),'pixels':int(mask.sum()),'status':'PSF shape diagnostic only, not a replacement for predictive errors'})
Path('wide-beam-check.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
