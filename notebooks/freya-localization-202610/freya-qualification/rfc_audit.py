import sys,json
from pathlib import Path
import numpy as np
from astropy.io import fits
from astropy.coordinates import SkyCoord
from astropy.wcs import WCS
from scipy.interpolate import RectBivariateSpline
from scipy.optimize import least_squares
sys.path.insert(0,str(Path('../revision-20261030').resolve()))
from localization import peak_position
D=Path('../230325aaag');cat=np.load(D/'rfc_idict.npz',allow_pickle=True)['idict'].item();rows=[]
for i,name in enumerate(cat['jname']):
 f=D/'icrs_image'/(name+'-dirty.fits')
 if not f.exists():continue
 ref=SkyCoord(cat['position'][i].icrs.frame);row={'name':name}
 for kind in ['dirty','image']:
  try:
   pos,off,amp,pix,cut=peak_position(D/'icrs_image'/(name+'-'+kind+'.fits'),ref,100)
   row[kind]={'offset':off.tolist(),'amplitude':amp}
  except Exception as e:row[kind]={'failure':str(e)}
 with fits.open(f) as h:
  a=h[0].data.squeeze();w=WCS(h[0].header).celestial
  cx,cy=w.world_to_pixel(ref);cx,cy=float(cx),float(cy)
  ix,iy=int(round(cx)),int(round(cy));half=100
  data=a[iy-half:iy+half+1,ix-half:ix+half+1]
 psf=fits.getdata(D/'icrs_image'/(name+'-psf.fits')).squeeze();py,px=np.unravel_index(np.argmax(psf),psf.shape)
 ps=psf[py-160:py+161,px-160:px+161];spl=RectBivariateSpline(np.arange(-160,161),np.arange(-160,161),ps)
 yy,xx=np.mgrid[-half:half+1,-half:half+1]
 def model(p):return p[2]*spl.ev(yy-p[1],xx-p[0])+p[3]
 def residual(p):return (model(p)-data).ravel()
 sol=least_squares(residual,[0,0,np.max(data),0],bounds=([-50,-50,0,-np.inf],[50,50,np.inf,np.inf]),max_nfev=200)
 pos=SkyCoord(w.pixel_to_world(ix+sol.x[0],iy+sol.x[1]).icrs.frame)
 off=ref.spherical_offsets_to(pos)
 row['psf_fit']={'success':bool(sol.success),'offset':[o.arcsec for o in off], 'amplitude':sol.x[2],'residual_rms_over_peak':float(np.std(residual(sol.x))/sol.x[2]),'near_shift_boundary':bool(np.any(np.abs(sol.x[:2])>49))}
 rows.append(row);print(json.dumps(row),flush=True)
Path('rfc-audit.json').write_text(json.dumps(rows,indent=2))
