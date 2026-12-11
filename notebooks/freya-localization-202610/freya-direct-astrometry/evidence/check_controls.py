from pathlib import Path
import json,numpy as np
from scipy.stats import chi2
r=json.loads(Path('source-fits.json').read_text());early=json.loads(Path('early-source-fits.json').read_text());late=json.loads(Path('late-source-fits.json').read_text());parity=json.loads(Path('full-source-fits.json').read_text())
d=np.array([b['offset_arcsec'] for b in late])-np.array([a['offset_arcsec'] for a in early]);C=np.array([4*np.array(a['injection_cov_arcsec2']) for a in r]);W=np.linalg.inv(C);cov=np.linalg.inv(W.sum(axis=0));mu=cov@np.einsum('nij,nj->i',W,d);res=d-mu;stat=float(np.einsum('ni,nij,nj',res,W,res));records=[]
for prefix in ['', 'local-']:
 refs=json.loads(Path(prefix+'injection-recoveries.json').read_text());burst=json.loads(Path(prefix+'burst-injections.json').read_text());allsets=refs+[burst]
 for i,a in enumerate(allsets):
  cal=np.array([x['error_arcsec'] for x in a['calibration']]);val=np.array([x['error_arcsec'] for x in a['validation']]);m=cal.mean(axis=0);covar=np.cov(cal.T);z=np.einsum('ni,ij,nj->n',val-m,np.linalg.inv(covar),val-m)
  records.append({'pipeline':prefix or 'wide','source_index':i,'calibration_count':len(cal),'validation_count':len(val),'calibration_mean_arcsec':m.tolist(),'validation_mean_arcsec':val.mean(axis=0).tolist(),'validation_cov_arcsec2':np.cov(val.T).tolist(),'validation_fraction_inside_gaussian_68_ellipse':float(np.mean(z<=chi2.ppf(.68,2))),'validation_fraction_inside_gaussian_95_ellipse':float(np.mean(z<=chi2.ppf(.95,2))),'failures_validation':sum(not t['success'] or t['boundary'] for t in a['validation'])})
out={'time_split':{'late_minus_early_per_source_arcsec':d.tolist(),'weighted_common_change_arcsec':mu.tolist(),'estimated_cov_arcsec2':cov.tolist(),'residual_chi2_diagnostic':stat,'residual_df':10,'caveat':'Noise covariance approximated as four times full-integration injection covariance. Sidelobes/confusion shared between halves can make this conservative; not an independent temporal calibration.'},'fitter_parity_max_arcsec':float(np.max(abs(np.array([a['offset_arcsec'] for a in r])-np.array([a['offset_arcsec'] for a in parity])))),'independent_recovery_checks':records}
Path('control-checks.json').write_text(json.dumps(out,indent=2));print(json.dumps(out,indent=2))
