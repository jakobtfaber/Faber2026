from pathlib import Path
import json,numpy as np
from scipy.special import logsumexp
from infer_position import infer
rng=np.random.default_rng(230325916);rows=json.loads(Path('epochmix-source-fits.json').read_text());recovery=json.loads(Path('epochmix-injection-recoveries.json').read_text());burst=json.loads(Path('epochmix-burst-source-fits.json').read_text())[0];bi=json.loads(Path('epochmix-burst-injections.json').read_text());fresh=json.loads(Path('fresh-validation.json').read_text());time=json.loads(Path('time-transfer.json').read_text())
for r,re in zip(rows,recovery):
 a=np.array([v['error_arcsec'] for v in re['calibration']]);r['injection_cov_arcsec2']=(2*np.cov(a.T)*(1+1/len(a))).tolist();r['offset_arcsec']=(np.array(r['offset_arcsec'])-a.mean(axis=0)).tolist()
be=np.array([v['error_arcsec'] for v in bi['calibration']]);cache=infer(rows,burst,be,prior_scale=10.,grid_n=28,corr_nodes=5,scatter_max=100.,temporal=time,return_cache=True);K=cache['K'];P=cache['P'];lpbase=cache['log_base'];Lpred=np.linalg.cholesky(cache['targetcov']);M=len(lpbase);G=cache['G'];n=len(rows);Ccat=cache['catalog_base']+.5*cache['catalog_common_adjustment'];Lcat=np.linalg.cholesky(Ccat);coords=cache['coords'];truthnoise=[]
for i in range(n):
 a=np.array([v['error_arcsec'] for v in fresh[i]['recoveries']]);cal=np.array([v['error_arcsec'] for v in recovery[i]['calibration']]);truthnoise.append((a-cal.mean(axis=0))@G[2*i:2*i+2].T)
trueburst=np.array([v['error_arcsec'] for v in fresh[-1]['recoveries']]);workingburst=be.mean(axis=0)+np.sqrt(2)*(be-be.mean(axis=0));Ltime=np.linalg.cholesky(time['target_cov_arcsec2']);out=[]
for name,sigma,curvature in [('plane_sigma0',0,0),('plane_sigma0p3',.3,0),('plane_sigma1',1,0),('plane_sigma3',3,0),('curvature_stress',.3,.5)]:
 covered=[];jitter=sigma*np.linalg.cholesky(np.array([[1,.3],[.3,1]]));mean=np.c_[curvature*coords[:,1]**2,-curvature*coords[:,1]**2]
 for trial in range(600):
  err=np.array([a[rng.integers(len(a))] for a in truthnoise]);Y=mean+err+rng.normal(size=(n,2))@jitter.T+(Lcat@rng.normal(size=2*n)).reshape(n,2)
  lp=lpbase-.5*np.einsum('i,mij,j->m',Y.ravel(),P,Y.ravel());prob=np.exp(lp-logsumexp(lp));mu=np.einsum('mij,j->mi',K,Y.ravel());pick=rng.choice(M,2500,p=prob);draw=mu[pick]+np.einsum('mij,mj->mi',Lpred[pick],rng.normal(size=(len(pick),2)))+workingburst[rng.integers(len(workingburst),size=len(pick))]+rng.multivariate_normal(time['target_correction_arcsec'],time['target_cov_arcsec2'],len(pick))
  true=rng.normal(size=2)@jitter.T+trueburst[rng.integers(len(trueburst))]+np.array(time['target_correction_arcsec'])+Ltime@rng.normal(size=2)
  q=np.quantile(draw,[.025,.16,.84,.975],axis=0);center=np.median(draw,axis=0);C=np.cov(draw.T);inv=np.linalg.inv(C);rad=np.einsum('mi,ij,mj->m',draw-center,inv,draw-center);rt=(true-center)@inv@(true-center)
  covered.append([*((true>=q[1])&(true<=q[2])).tolist(),*((true>=q[0])&(true<=q[3])).tolist(),rt<=np.quantile(rad,.68),rt<=np.quantile(rad,.95)])
 rates=np.mean(covered,axis=0);r={'scenario':name,'trials':600,'true_spatial_sigma_arcsec':sigma,'curvature_arcsec_per_deg_squared':curvature,'coverage_labels':['east68','north68','east95','north95','joint68','joint95'],'coverage':rates.tolist(),'monte_carlo_standard_error':np.sqrt(rates*(1-rates)/600).tolist()};out.append(r);Path('simulation-broad-prior-validation.json').write_text(json.dumps({'status':'model and stress-test diagnostics; not universal confidence calibration','source_noise':'fresh real-background recoveries, not Gaussian draws','catalogue_correlation_fraction':.5,'intrinsic_coordinate_correlation':.3,'posterior_quadrature':'28 scatter nodes, 5 correlation nodes, sigma maximum 100 arcsec; broad 10 arcsec prior; separate validation seed after scale-3 stress check','scenarios':out},indent=2));print(json.dumps(r),flush=True)
