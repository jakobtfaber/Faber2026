"""Exploratory astrometry; sky offsets in arcsec, celestial positions in ICRS."""
import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
from scipy.interpolate import RectBivariateSpline
from scipy.optimize import minimize, minimize_scalar

def peak_position(path, reference, size=300):
    with fits.open(path) as hd:
        data = hd[0].data.squeeze().copy()
        wcs = WCS(hd[0].header).celestial
    reference = SkyCoord(reference.icrs.frame)
    cx, cy = wcs.world_to_pixel(reference)
    ix, iy = int(np.floor(cx)), int(np.floor(cy))
    x0, y0 = ix-size//2, iy-size//2
    if x0 < 0 or y0 < 0 or x0+size > data.shape[1] or y0+size > data.shape[0]:
        raise ValueError('Peak window outside image')
    cut = data[y0:y0+size, x0:x0+size]
    if not np.isfinite(cut).all():
        raise ValueError('Nonfinite peak window')
    spline = RectBivariateSpline(np.arange(size), np.arange(size), cut)
    start = np.array(np.unravel_index(np.argmax(cut), cut.shape), dtype=float)
    result = minimize(lambda q: -spline.ev(q[0], q[1]), start,
                      jac=lambda q: -np.array([spline.ev(*q, dx=1), spline.ev(*q, dy=1)]),
                      bounds=[(0, size-1)]*2, method='L-BFGS-B',
                      options={'gtol': 1e-12, 'ftol': 1e-15})
    if not result.success or np.any(result.x < 1) or np.any(result.x > size-2):
        raise RuntimeError('Peak optimization failed or reached window edge: '+str(result.message))
    py, px = result.x
    gradient = np.array([spline.ev(py,px,dx=1),spline.ev(py,px,dy=1)])
    hessian = np.array([[spline.ev(py,px,dx=2),spline.ev(py,px,dx=1,dy=1)],
                        [spline.ev(py,px,dx=1,dy=1),spline.ev(py,px,dy=2)]])
    if np.linalg.norm(gradient) > 1e-7*max(abs(float(-result.fun)),1e-12) or np.max(np.linalg.eigvalsh(hessian)) >= 0:
        raise RuntimeError('Spline solution is not a stationary local maximum')
    position = SkyCoord(wcs.pixel_to_world(x0+px, y0+py).icrs.frame)
    east, north = reference.spherical_offsets_to(position)
    return position, np.array([east.arcsec, north.arcsec]), float(-result.fun), (x0+px, y0+py), cut

def design(ra, dec, target_ra, target_dec, model='ra'):
    columns = [np.ones(len(ra))]
    if model in ('ra', 'plane'):
        columns.append(np.asarray(ra)-target_ra)
    if model == 'plane':
        columns.append(np.asarray(dec)-target_dec)
    return np.column_stack(columns)

def at_variance(X, y, err, variance):
    var = np.asarray(err)**2+variance
    A = X/np.sqrt(var[:, None])
    if np.linalg.matrix_rank(A) != X.shape[1]:
        raise ValueError('Rank-deficient calibration')
    beta = np.linalg.lstsq(A, y/np.sqrt(var), rcond=None)[0]
    residual = y-X@beta
    nll = .5*np.sum(residual**2/var+np.log(2*np.pi*var))
    cov = np.linalg.inv(A.T@A)
    return float(nll), beta, cov, residual

def fit_scatter(X, y, err):
    y, err = np.asarray(y), np.asarray(err)
    if len(y) <= X.shape[1] or np.any(err <= 0) or not np.isfinite(y).all():
        raise ValueError('Insufficient or invalid calibration data')
    upper = max(1., 10*np.var(y))
    grid = np.r_[0., np.geomspace(1e-10, upper, 90)]
    values = np.array([at_variance(X, y, err, v)[0] for v in grid])
    k = int(np.argmin(values))
    if k == len(grid)-1:
        raise RuntimeError('Variance search upper edge reached')
    opt = minimize_scalar(lambda v: at_variance(X, y, err, v)[0],
                          bounds=(grid[max(0,k-1)],grid[k+1]), method='bounded',
                          options={'xatol': 1e-12})
    if not opt.success:
        raise RuntimeError('Variance optimization failed')
    v = float(opt.x) if opt.fun < values[0] else 0.
    nll, beta, cov, residual = at_variance(X,y,err,v)
    return {'variance':v, 'sigma':np.sqrt(v), 'beta':beta, 'cov':cov,
            'residual':residual, 'nll':nll}

def prediction(fit, target, stat):
    calibration_variance = float(target@fit['cov']@target)
    return {'correction':float(target@fit['beta']),
            'calibration_sigma':np.sqrt(calibration_variance),
            'conditional_total_sigma':np.sqrt(stat**2+fit['variance']+calibration_variance)}

def bootstrap(X, y, err, target, stat, count=500, seed=230325):
    """Parametric diagnostic under the fitted Gaussian model, not calibrated coverage."""
    base = fit_scatter(X,y,err)
    rng = np.random.default_rng(seed)
    out=[]
    for _ in range(count):
        simulated = X@base['beta']+rng.normal(size=len(y))*np.sqrt(err**2+base['variance'])
        f=fit_scatter(X,simulated,err)
        p=prediction(f,target,stat)
        out.append([p['correction'],f['sigma'],p['conditional_total_sigma']])
    return np.asarray(out)
