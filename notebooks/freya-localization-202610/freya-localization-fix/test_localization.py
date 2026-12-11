import tempfile
from pathlib import Path
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
import astropy.units as u
from localization import peak_position, fit_scatter, prediction

with tempfile.TemporaryDirectory() as d:
    w=WCS(naxis=2)
    w.wcs.ctype=['RA---SIN','DEC--SIN']; w.wcs.crval=[88.1875,74.20075]
    w.wcs.radesys='FK5'; w.wcs.equinox=2000.
    w.wcs.crpix=[51.,51.]; w.wcs.cdelt=[-.3/3600,.3/3600]
    yy,xx=np.mgrid[:100,:100]
    truth=SkyCoord(w.pixel_to_world(52.37,48.23).icrs.frame)
    reference=SkyCoord(w.pixel_to_world(50.23,49.71).icrs.frame)
    p=Path(d)/'synthetic.fits'
    fits.writeto(p,np.exp(-((xx-52.37)**2+(yy-48.23)**2)/32),w.to_header())
    recovered,offset,*_=peak_position(p,reference,40)
    assert truth.separation(recovered).arcsec < .001
    expected=np.array([a.arcsec for a in reference.spherical_offsets_to(truth)])
    assert np.max(np.abs(offset-expected)) < .001
    assert abs((truth.ra.deg-reference.ra.deg)*3600-expected[0]) > 1
    fits.writeto(p,np.exp(-((xx-30)**2+(yy-49)**2)/32),w.to_header(),overwrite=True)
    try:
        peak_position(p,reference,40)
    except RuntimeError:
        pass
    else:
        raise AssertionError('Window-edge peak accepted')
X=np.column_stack([np.ones(6),np.arange(6)-2.5])
y=X@np.array([.4,-.2]); err=np.full(6,.1)
f=fit_scatter(X,y,err)
assert f['variance']==0
assert np.allclose(f['beta'],[.4,-.2])
p=prediction(f,np.array([1.,0]),.17)
assert np.isclose(p['conditional_total_sigma']**2,.17**2+.1**2/6)
r=np.array([1.,-1.,0.,0.,-1.,1.])
f=fit_scatter(np.ones((6,1)),r,err)
assert np.isclose(f['variance'],np.mean(r*r)-.01,atol=1e-6)
assert np.isclose(prediction(f,np.ones(1),.17)['calibration_sigma']**2,np.mean(r*r)/6)
print('PASS: fractional-pixel high-declination recovery; zero-scatter boundary; analytic variance; correction uncertainty')

truth=SkyCoord(88.18*u.deg,74.2*u.deg)
bias=np.array([-.8,.6])
observed=truth.spherical_offsets_by(bias[0]*u.arcsec,bias[1]*u.arcsec)
xx=np.column_stack([np.ones(6),np.arange(6)-2.5])
correction=np.array([prediction(fit_scatter(xx,np.full(6,b),np.full(6,.1)),np.array([1.,0.]),.1)['correction'] for b in bias])
corrected=observed.spherical_offsets_by(-correction[0]*u.arcsec,-correction[1]*u.arcsec)
assert truth.separation(corrected).arcsec < 1e-4
print('PASS: excluded edge peak rejection; fitted correction sign recovers synthetic position')
