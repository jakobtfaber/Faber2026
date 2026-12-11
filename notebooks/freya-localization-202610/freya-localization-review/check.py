import numpy as np, os, glob
import matplotlib.pyplot as plt
from astropy.io import fits
from astropy.wcs import WCS
import astropy.units as u
from astropy.coordinates import SkyCoord
from scipy.interpolate import RectBivariateSpline as rbs
from scipy.optimize import minimize
from scipy.ndimage import shift
import warnings; warnings.filterwarnings("ignore")
from casatools import image as imtool
from casatasks import exportfits

D = "/media/ubuntu/ssd/jfaber/freya_localization/230325aaag"
scl = 0.3   # arcsec per pixel in the closeup and calibrator images

def fit_src(image, ira, idec, nside=100):
    nont = int(nside/2)
    mydata = image[idec-nont:idec+nont, ira-nont:ira+nont]
    if idec-nont < 0 or idec+nont >= image.shape[0] or ira-nont < 0 or ira+nont >= image.shape[1]: return None
    if not mydata[nont, nont] > 0.: return None
    x = np.arange(nside)-(nside/2.+0.5); y = np.arange(nside)-(nside/2.+0.5)
    p = rbs(x, y, mydata)
    manyx = np.linspace(x.min(), x.max(), nside*20); manyy = np.linspace(y.min(), y.max(), nside*20)
    interps = p(manyx, manyy); wrs = np.where(interps == interps.max())
    return interps.max(), manyx[wrs[0]][0], manyy[wrs[1]][0]   # amp, dDec pix, dRA pix (image x)

def line_model(pars, x): return pars[0]*np.array(x) + pars[1]

class StraightLineIntrinsicScatterModel:
    def __init__(s, x, y, yerr): s.x = np.asarray(x); s.y = np.asarray(y); s.yerr = np.asarray(yerr)
    def ln_likelihood(s, pars):
        a, b, lnV = pars
        if a < -2 or a > 2 or b < -10 or b > 10 or lnV < -2 or lnV > 2: return -np.inf
        V = np.exp(lnV); dy = s.y - line_model([a, b], s.x); var = s.yerr**2 + V
        return -0.5*np.sum(dy**2/var + np.log(2*np.pi*var))
frbpos=SkyCoord("05h52m45s", "+74d12m02.7s", unit=("hourangle","deg"))
fcl=D+"/img2/imgx_closeup.fits"; fpsf=D+"/img2/imgx_psf.fits"
d3 = fits.open(fcl); image3 = d3[0].data[0,0]; w3 = WCS(d3[0].header)
dpsf = fits.open(fpsf)[0].data[0,0]
pc = w3.wcs_world2pix(np.array([[frbpos.ra.deg, frbpos.dec.deg, 1.405e9, 1.]]), 0)
rapix = int(np.floor(pc[0,0])); depix = int(np.floor(pc[0,1]))
famp, myfdec, myfra = fit_src(image3, rapix, depix, nside=400)
fra = -scl*myfra; fdec = scl*myfdec
fit_ra = frbpos.ra + fra*u.arcsec; fit_dec = frbpos.dec + fdec*u.arcsec
fitpos = SkyCoord(fit_ra, fit_dec)
print("fit_src amplitude %.4f Jy/beam; offset from phase center RA %.2f, Dec %.2f arcsec" % (famp, fra, fdec))
print("fitted position:", fitpos.to_string("hmsdms"))
idict = np.load(D+"/rfc_idict.npz", allow_pickle=True)["idict"].item()
rows = []
for i, n in enumerate(idict["jname"]):
    f = D+"/icrs_image/"+n+"-dirty.fits"
    if not os.path.exists(f): rows.append((n, idict["flux"][i], np.nan, np.nan, np.nan, "no image")); continue
    d = fits.open(f); image = d[0].data[0,0]; w = WCS(d[0].header)
    pcc = w.wcs_world2pix(np.array([[idict["position"][i].ra.deg, idict["position"][i].dec.deg, 1.405e9, 1.]]), 0)
    pp = fit_src(image, int(np.floor(pcc[0,0])), int(np.floor(pcc[0,1])), nside=300)
    if pp is None: rows.append((n, idict["flux"][i], np.nan, np.nan, np.nan, "fit failed")); continue
    a, fx_, fy_ = pp; r = np.hypot(fx_, fy_)
    rows.append((n, idict["flux"][i], a, -scl*fy_, scl*fx_, "used" if r <= 10 else "rejected, %.1f pixels" % r))
print("%-11s %7s %9s %8s %8s  %s" % ("name", "RFCflux", "amp", "dRA", "dDec", "status"))
for r in rows: print("%-11s %7.3f %9.4f %8.2f %8.2f  %s" % r)
used = [r for r in rows if r[5] == "used" and r[2] > 0.001]
fx = np.array([r[3] for r in used]); fy = np.array([r[4] for r in used])
mmyx = np.array([idict["position"][idict["jname"].index(r[0])].ra.deg for r in used]); mmyflux = np.array([r[1] for r in used])
mmyerr = 0.45*25./(1000.*mmyflux)
rx = minimize(lambda p: -StraightLineIntrinsicScatterModel(mmyx, fx, mmyerr).ln_likelihood(p), x0=[0.01,0,0], method="BFGS")
ry = minimize(lambda p: -StraightLineIntrinsicScatterModel(mmyx, fy, mmyerr).ln_likelihood(p), x0=[0.01,0,0], method="BFGS")
sig_sys_ra = np.sqrt(np.exp(rx.x[2])); sig_sys_dec = np.sqrt(np.exp(ry.x[2]))
frbx = fit_ra.deg
off_ra = line_model(rx.x[:2], frbx); off_dec = line_model(ry.x[:2], frbx)
print("\nRA fit  (slope, intercept, lnV):", np.round(rx.x, 4), " sigma %.2f arcsec; raw std %.2f" % (sig_sys_ra, fx.std()))
print("Dec fit (slope, intercept, lnV):", np.round(ry.x, 4), " sigma %.2f arcsec; raw std %.2f" % (sig_sys_dec, fy.std()))
print("offset at FRB RA: RA %.2f, Dec %.2f arcsec" % (off_ra, off_dec))

from scipy.optimize import minimize_scalar
print("OPTIMIZER", rx.success, rx.message, ry.success, ry.message)
print("HEADER", {k:d3[0].header.get(k) for k in ["CTYPE1","CTYPE2","CDELT1","CDELT2","CRPIX1","CRPIX2","CRVAL1","CRVAL2"]})
print("CENTER PIXEL",pc)
pixel=[rapix+myfra+0.5,depix+myfdec+0.5,0,0]
world=w3.wcs_pix2world([pixel],0)[0]
print("WCS PEAK",world[:2],SkyCoord(*world[:2],unit="deg").to_string("hmsdms"))
print("COSDEC",np.cos(frbpos.dec.radian))
print("FULL DATA",repr(mmyx),repr(fx),repr(fy),repr(mmyerr))
X=np.column_stack([mmyx-mmyx.mean(),np.ones(len(mmyx))])
for label,Y,res in [("RA",fx,rx),("Dec",fy,ry)]:
 def prof(v,detail=False):
  var=mmyerr**2+v
  beta=np.linalg.lstsq(X/np.sqrt(var[:,None]),Y/np.sqrt(var),rcond=None)[0]
  r=Y-X@beta
  nll=0.5*np.sum(r*r/var+np.log(2*np.pi*var))
  return (nll,beta,r) if detail else nll
 opt=minimize_scalar(prof,bounds=(0,2),method="bounded")
 for v in [opt.x,np.exp(-2),np.exp(res.x[2]),0]:
  val,beta,r=prof(v,True)
  print("PROFILE",label,"sigma",np.sqrt(v),"nll",val,"beta_centered",beta,"resid_std",r.std(),"rms_dof",np.sqrt(np.sum(r*r)/4),"predict",np.array([frbpos.ra.deg-mmyx.mean(),1])@beta)
 print("ORIGINAL_NLL",label,-StraightLineIntrinsicScatterModel(mmyx,Y,mmyerr).ln_likelihood(res.x))
print("CALIBRATOR CENTERS")
for r in used:
 i=idict["jname"].index(r[0]); c=idict["position"][i]
 h=fits.getheader(D+"/icrs_image/"+r[0]+"-dirty.fits"); wc=WCS(h)
 p=wc.wcs_world2pix([[c.ra.deg,c.dec.deg,1.405e9,1]],0)[0]
 print(r[0],c.ra.deg,c.dec.deg,p[:2],h.get("CDELT1"),h.get("CDELT2"))
