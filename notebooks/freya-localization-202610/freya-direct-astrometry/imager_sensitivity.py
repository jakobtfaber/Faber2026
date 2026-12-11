from pathlib import Path
import json,shutil
from astropy.coordinates import SkyCoord
import astropy.units as u
rows=json.loads(Path('epochmix-source-fits.json').read_text());wide=json.loads(Path('early-source-fits.json').read_text())
for r,w in zip(rows,wide):
 ref=SkyCoord(r['ra']*u.deg,r['dec']*u.deg);pos=SkyCoord(*w['position_deg'],unit=u.deg);e,n=ref.spherical_offsets_to(pos);r.update(position_deg=w['position_deg'],offset_arcsec=[e.arcsec,n.arcsec],image='early-dirty.fits')
Path('epochwide-source-fits.json').write_text(json.dumps(rows,indent=2));burst=json.loads(Path('epochmix-burst-source-fits.json').read_text());b=json.loads(Path('burst-source-fits.json').read_text())[0];burst[0]['position_deg']=b['position_deg'];burst[0]['image']='../230325aaag/images/frb-dirty.fits';Path('epochwide-burst-source-fits.json').write_text(json.dumps(burst,indent=2))
for name in ['injection-recoveries.json','burst-injections.json']:shutil.copyfile('epochmix-'+name,'epochwide-'+name)
Path('imager-sensitivity-scope.json').write_text(json.dumps({'scope':'Replace CASA positions with matched-epoch WSClean positions while holding uncertainty model and injection bias correction fixed. Isolates position sensitivity; not a separate accepted error calibration.'},indent=2))
