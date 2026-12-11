from pathlib import Path
import pandas as pd,numpy as np,json
from astropy.coordinates import SkyCoord
from astropy.io import fits
from astropy.wcs import WCS
from astropy.time import Time
import astropy.units as u
from casatools import table
D=Path('/media/ubuntu/data/localization_processing/230325aaag')
df=pd.read_pickle('nvss.pkl')
target=SkyCoord(88.1875*u.deg,74.20075*u.deg)
sub=df[(df.dec>70)&(df.dec<77)&(df.ra>78)&(df.ra<100)].copy()
coord=SkyCoord(sub.ra.to_numpy()*u.deg,sub.dec.to_numpy()*u.deg)
sub['separation_deg']=coord.separation(target).deg
sub=sub[(sub.separation_deg<3)&(sub.flux_20_cm>50)&(sub.major_axis<20)]
sub=sub.sort_values('separation_deg');sub.to_csv('nvss_candidates.csv',index=False)
print(sub[['ra','dec','flux_20_cm','major_axis','ra_error','dec_error','separation_deg']].to_string(index=False))
for name in ['field.ms','230325aaag_full.ms','frb_bp.ms','2023-03-25_J0501+7128.ms']:
 t=table();t.open(str(D/name),nomodify=True)
 times=t.getcol('TIME'); ants=np.unique(np.r_[t.getcol('ANTENNA1'),t.getcol('ANTENNA2')])
 print(name,'rows',t.nrows(),'times',len(np.unique(times)),Time(np.array([times.min(),times.max()])/86400,format='mjd').iso,'antennas',len(ants),'columns',t.colnames());t.close()
