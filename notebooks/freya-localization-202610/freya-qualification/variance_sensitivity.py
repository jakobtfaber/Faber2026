"""Restricted Gaussian likelihood sensitivity; no coverage calibration."""
from pathlib import Path
import json
import numpy as np,pandas as pd
from scipy.optimize import minimize_scalar,brentq
x=pd.read_csv('field-measurements.csv');x=x[(x.status=='eligible')&(x.role=='calibration')]
out={'status':'diagnostic restricted likelihood; fixed approximate source errors; not calibrated confidence bounds','n':len(x),'axes':[]}
if len(x)>1:
 for axis in ['east','north']:
  y=x[axis].to_numpy();e=x[axis+'_error'].to_numpy()
  def fit(v):
   w=1/(e*e+v);mu=np.sum(w*y)/w.sum()
   return .5*(np.sum(np.log(e*e+v)+w*(y-mu)**2)+np.log(w.sum())),mu,1/w.sum()
  upper=max(1,10*np.var(y));grid=np.r_[0,np.geomspace(1e-10,upper,200)]
  while np.argmin([fit(v)[0] for v in grid])==len(grid)-1:
   upper*=10;grid=np.r_[0,np.geomspace(1e-10,upper,200)]
  k=np.argmin([fit(v)[0] for v in grid]);r=minimize_scalar(lambda v:fit(v)[0],bounds=(grid[max(0,k-1)],grid[k+1]),method='bounded')
  if not r.success:raise RuntimeError('Restricted likelihood optimizer failed')
  v=r.x if r.fun<fit(0)[0] else 0.;score,mu,cv=fit(v)
  hi=max(1,2*v)
  while 2*(fit(hi)[0]-score)<2.705543454:hi*=2
  support=brentq(lambda q:2*(fit(q)[0]-score)-2.705543454,v,hi)
  out['axes'].append({'axis':axis,'offset_arcsec':mu,'intrinsic_sigma_arcsec':np.sqrt(v),'correction_sigma_conditional_arcsec':np.sqrt(cv),'variance_boundary':v==0.,'sigma_at_twice_log_likelihood_drop_2p7055_arcsec':np.sqrt(support),'support_threshold_note':'Asymptotic reference value only; not a calibrated 95 percent bound at small sample or boundary.'})
Path('variance-sensitivity.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
