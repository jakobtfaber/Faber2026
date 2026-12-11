from pathlib import Path
import json,numpy as np,pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u
rows=[]
for line in Path('rfc_2026c_cat.txt').read_text().splitlines():
 if line.startswith('#') or not line.strip():continue
 ra=(float(line[26:28])+float(line[29:31])/60+float(line[32:41])/3600)*15;dec=(float(line[43:45])+float(line[46:48])/60+float(line[49:57])/3600)*(-1 if line[42]=='-' else 1)
 rows.append({'name':line[:14].strip(),'ra':ra,'dec':dec,'east_error_arcsec':float(line[59:65])/1000*np.cos(np.deg2rad(dec)),'north_error_arcsec':float(line[66:72])/1000,'correlation':float(line[75:81])})
c=SkyCoord([r['ra'] for r in rows]*u.deg,[r['dec'] for r in rows]*u.deg);out=[]
for table in ['bridge_sample.csv','frozen_sample.csv']:
 for i,r in pd.read_csv(Path('../qualification-20261030')/table).iterrows():
  q=SkyCoord(r.ra*u.deg,r.dec*u.deg);j,sep,_=q.match_to_catalog_sky(c);j=int(j);out.append({'sample':table,'index':int(i),'nvss_ra':r.ra,'nvss_dec':r.dec,'closest_rfc':rows[j],'separation_arcsec':float(sep.arcsec)})
Path('rfc-crossmatch.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
