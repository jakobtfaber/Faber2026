import pandas as pd,numpy as np
from astropy.coordinates import SkyCoord
import astropy.units as u
x=pd.read_pickle('nvss.pkl');c=SkyCoord(x.ra.to_numpy()*u.deg,x.dec.to_numpy()*u.deg);center=SkyCoord(89.11*u.deg,71.63*u.deg);sep=c.separation(center).deg
m=(sep<2)&(x.flux_20_cm>200)&(x.limit_major_axis=='<')&(x.limit_minor_axis=='<')&(x.major_axis<20)
y=x[m].copy();y['separation_deg']=sep[m];y['role']='additional_transfer_control';y=y.sort_values(['ra','dec']);y.to_csv('bridge_sample.csv',index=False);print(y[['ra','dec','flux_20_cm','separation_deg']].to_string(index=False))
