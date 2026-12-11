from pathlib import Path
import sys,json
import pandas as pd
import astropy.units as u
from astropy.coordinates import SkyCoord
sys.path.insert(0,str(Path('../revision-20261030').resolve()))
import localization
original=localization.minimize
out=[]
for tag in ['field-dirty','voltage','voltage-dirty']:
 for _,row in pd.read_csv(tag+'-measurements.csv').iterrows():
  if not str(row.status).startswith('Peak optimization failed'):continue
  captured=[]
  def record(*a,**k):
   r=original(*a,**k);captured.append(r);return r
  localization.minimize=record
  try:localization.peak_position(row.image,SkyCoord(row.ra*u.deg,row.dec*u.deg),20)
  except RuntimeError as e:
   r=captured[-1];out.append({'image':row.image,'ra':row.ra,'dec':row.dec,'optimizer_success':bool(r.success),'pixel_in_window':r.x.tolist(),'permitted_interior':[1,18],'classification':'window edge' if r.success else 'optimizer failure','original_message':str(e)})
  finally:localization.minimize=original
Path('peak-rejection-classification.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
