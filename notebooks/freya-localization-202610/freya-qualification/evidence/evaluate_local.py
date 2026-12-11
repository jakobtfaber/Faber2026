from pathlib import Path
import sys,json
import pandas as pd,numpy as np
sys.path.insert(0,str(Path('../revision-20261030').resolve()))
from localization import fit_scatter,prediction
x=pd.read_csv('field-measurements.csv');x=x[x.status=='eligible'];train=x[x.role=='calibration'];test=x[x.role=='validation']
result={'eligible_count':len(x),'calibration_count':len(train),'validation_count':len(test),'frozen_selection_preserved':True,'scientific_status':'exploratory, qualification not established', 'held_out_test':'diagnostic only' if len(test)>=2 else 'insufficient validation sources', 'variance_estimate':'maximum likelihood point estimate; small sample uncertainty not propagated'}
if len(train)>1:
 fits=[];checks=[]
 for axis in ['east','north']:
  f=fit_scatter(np.ones((len(train),1)),train[axis].to_numpy(),train[axis+'_error'].to_numpy())
  p=prediction(f,np.ones(1),0.)
  records=[]
  for _,r in test.iterrows():
   residual=r[axis]-p['correction'];sd=np.sqrt(r[axis+'_error']**2+f['variance']+p['calibration_sigma']**2)
   records.append({'ra':r.ra,'dec':r.dec,'residual':residual,'estimated_sigma':sd,'standardized_residual':residual/sd})
  fits.append({'axis':axis,'offset':p['correction'],'intrinsic_sigma':f['sigma'],'correction_sigma':p['calibration_sigma'],'validation':records})
 result['axis_fits']=fits
 result['gross_inconsistency_alarm']=any(abs(r['standardized_residual'])>3 for a in fits for r in a['validation'])
 result['boundary_scatter_unconstrained']=[a['axis'] for a in fits if a['intrinsic_sigma']==0.]
 result['calibration_centroid_deg']=[float(train.ra.mean()),float(train.dec.mean())]
Path('local-validation.json').write_text(json.dumps(result,indent=2));print(json.dumps(result,indent=2))
