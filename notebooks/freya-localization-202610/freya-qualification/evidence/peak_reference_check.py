from pathlib import Path
import sys,json
import numpy as np
from astropy.coordinates import SkyCoord
import astropy.units as u
sys.path.insert(0,str(Path('../revision-20261030').resolve()))
from localization import peak_position
out=[]
for ra,dec in [(83.60145833,73.52547222),(85.38083333,73.16433333),(90.2655,73.69130556)]:
 ref=SkyCoord(ra*u.deg,dec*u.deg);base=peak_position('field-wide-dirty.fits',ref,20)[0];d=[]
 for east,north in [(8,0),(-8,0),(0,8),(0,-8)]:
  shifted=ref.spherical_offsets_by(east*u.arcsec,north*u.arcsec);pos=peak_position('field-wide-dirty.fits',shifted,20)[0];d.append(base.separation(pos).arcsec)
 out.append({'ra':ra,'dec':dec,'maximum_position_change_arcsec':float(max(d))})
Path('peak-reference-check.json').write_text(json.dumps({'method':'Shift search-window reference by plus/minus 8 arcsec on each axis. Optimizer initializes at image maximum, not reference coordinate. This tests anchoring, not absolute accuracy.','results':out},indent=2));print(out)
