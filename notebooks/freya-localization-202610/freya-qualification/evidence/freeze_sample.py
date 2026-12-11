import pandas as pd,numpy as np,json
from astropy.coordinates import SkyCoord
import astropy.units as u
from pathlib import Path
x=pd.read_csv('nvss_candidates.csv')
x=x[(x.separation_deg<1.5)&(x.limit_major_axis.str.strip()=='<')&(x.limit_minor_axis.str.strip()=='<')].copy()
allcat=pd.read_pickle('nvss.pkl');allcat=allcat[(allcat.dec>70)&(allcat.dec<77)&(allcat.ra>78)&(allcat.ra<100)]
coords=SkyCoord(allcat.ra.to_numpy()*u.deg,allcat.dec.to_numpy()*u.deg)
isolated=[]
for _,r in x.iterrows():
 dist=coords.separation(SkyCoord(r.ra*u.deg,r.dec*u.deg)).arcsec
 isolated.append(not np.any((dist>1)&(dist<60)&(allcat.flux_20_cm.to_numpy()>.1*r.flux_20_cm)))
x['isolated']=isolated;x=x[x.isolated].sort_values(['ra','dec'])
x['role']=['calibration' if i%2==0 else 'validation' for i in range(len(x))]
x.to_csv('frozen_sample.csv',index=False)
print(x[['ra','dec','flux_20_cm','role','separation_deg']].to_string(index=False))
