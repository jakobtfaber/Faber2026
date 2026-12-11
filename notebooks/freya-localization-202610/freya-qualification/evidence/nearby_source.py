import pandas as pd
from astropy.coordinates import SkyCoord
import astropy.units as u
x=pd.read_pickle('nvss.pkl');x=x[(x.ra>88)&(x.ra<89)&(x.dec>74)&(x.dec<75)]
c=SkyCoord(x.ra.to_numpy()*u.deg,x.dec.to_numpy()*u.deg);d=c.separation(SkyCoord(88.324958*u.deg,74.339306*u.deg)).arcsec
print(x.loc[d<60,['ra','dec','flux_20_cm','limit_major_axis','major_axis','limit_minor_axis','minor_axis','residual_code']].to_string(index=False))
