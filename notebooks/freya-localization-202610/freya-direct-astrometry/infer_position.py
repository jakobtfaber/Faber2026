"""Joint heteroscedastic Bayesian astrometric plane; analytic coefficient marginalization."""
from pathlib import Path
import json,sys
import numpy as np
from scipy.special import logsumexp
from scipy.stats import t
from numpy.polynomial.legendre import leggauss
from astropy.coordinates import SkyCoord
import astropy.units as u

origin=SkyCoord(88.1875*u.deg,74.20075*u.deg)
def project(c):
 a=c.ra.rad-origin.ra.rad;d=c.dec.rad;d0=origin.dec.rad;den=np.sin(d0)*np.sin(d)+np.cos(d0)*np.cos(d)*np.cos(a)
 return np.array([np.cos(d)*np.sin(a)/den,(np.cos(d0)*np.sin(d)-np.sin(d0)*np.cos(d)*np.cos(a))/den])*180/np.pi

def weights(grid):
 w=np.empty(len(grid));w[0]=(grid[1]-grid[0])/2;w[-1]=(grid[-1]-grid[-2])/2;w[1:-1]=(grid[2:]-grid[:-2])/2;return w

def infer(records,burst,burst_errors,model='plane',prior_scale=3.,grid_n=48,seed=230325703,corr_nodes=5,temporal=None,return_cache=False,scatter_max=30.):
 rng=np.random.default_rng(seed);n=len(records);coords=[];Y=[];Cnoise=[];Ccat=[];G=[];catalog_kinds=[]
 for r in records:
  c=SkyCoord(r['ra']*u.deg,r['dec']*u.deg);pos=c.spherical_offsets_by(r['offset_arcsec'][0]*u.arcsec,r['offset_arcsec'][1]*u.arcsec)
  xy=project(c);coords.append(xy);Y.append((project(pos)-xy)*3600)
  J=np.column_stack([(project(c.spherical_offsets_by(.001*u.arcsec,0*u.arcsec))-xy)*3600/.001,(project(c.spherical_offsets_by(0*u.arcsec,.001*u.arcsec))-xy)*3600/.001]);G.append(J)
  Cnoise.append(J@np.array(r['injection_cov_arcsec2'])@J.T);er,en=r['catalog_error_arcsec'];cr=r.get('catalog_correlation',0.);Ccat.append(J@np.array([[er*er,cr*er*en],[cr*er*en,en*en]])@J.T)
 catalog_kinds=[r.get('catalog','NVSS') for r in records]
 coords=np.array(coords);Y=np.array(Y);G=np.vstack(G);Cnoise=np.array(Cnoise);Ccat=np.array(Ccat)
 X=np.ones((n,1)) if model=='constant' else np.c_[np.ones(n),coords[:,1]] if model=='north' else np.c_[np.ones(n),coords]
 p=X.shape[1];Z=np.zeros((2*n,2*p))
 for i in range(n):Z[2*i,:p]=X[i];Z[2*i+1,p:]=X[i]
 target=SkyCoord(*burst['position_deg'],unit=u.deg);xy0=project(target);x0=np.ones(1) if model=='constant' else np.array([1,xy0[1]]) if model=='north' else np.r_[1,xy0];H=np.zeros((2,2*p));H[0,:p]=x0;H[1,p:]=x0
 # Calibration errors from Condon et al. 1998, section 5.2.3. Correlation is uncertain.
 # Positive common correlation fraction integrated uniformly over [0,1]; no floor is averaged away or added twice.
 floor=np.diag([.45**2,.56**2]);Gc=G.copy()
 for i,kind in enumerate(catalog_kinds):
  if kind!='NVSS':Gc[2*i:2*i+2]=0
 common=Gc@floor@Gc.T
 base=np.zeros((2*n,2*n));calblock=np.zeros_like(base)
 for i in range(n):
  base[2*i:2*i+2,2*i:2*i+2]=Cnoise[i]+Ccat[i]
  calblock[2*i:2*i+2,2*i:2*i+2]=Gc[2*i:2*i+2]@floor@Gc[2*i:2*i+2].T
 # Catalog rounding can put quoted variance slightly below the published floor.
 for i in range(n):
  diff=calblock[2*i:2*i+2,2*i:2*i+2]-Ccat[i];val,vec=np.linalg.eigh(diff);base[2*i:2*i+2,2*i:2*i+2]+=vec@np.diag(np.maximum(val,0))@vec.T
 sg=np.r_[0,np.geomspace(.003,scatter_max,grid_n)];sw=weights(sg);rn,rw=leggauss(corr_nodes);cn,cw=leggauss(corr_nodes);cn=(cn+1)/2;cw=cw/2
 sx,sy,rho,catrho=np.meshgrid(sg,sg,rn,cn,indexing='ij');sx=sx.ravel();sy=sy.ravel();rho=rho.ravel();catrho=catrho.ravel();M=len(sx)
 logw=(np.log(sw)[:,None,None,None]+np.log(sw)[None,:,None,None]+np.log(rw/2)[None,None,:,None]+np.log(cw)[None,None,None,:]);logw=np.broadcast_to(logw,(len(sg),len(sg),corr_nodes,corr_nodes)).ravel().copy();logw+=np.log(2*t.pdf(sx/prior_scale,3)/prior_scale)+np.log(2*t.pdf(sy/prior_scale,3)/prior_scale)
 extra=np.zeros((M,2,2));extra[:,0,0]=sx*sx;extra[:,1,1]=sy*sy;extra[:,0,1]=extra[:,1,0]=rho*sx*sy
 V=base[None,:,:]+catrho[:,None,None]*(common-calblock)[None,:,:]
 for i in range(n):V[:,2*i:2*i+2,2*i:2*i+2]+=extra
 sign,ldv=np.linalg.slogdet(V);assert np.all(sign>0);W=np.linalg.inv(V)
 A=np.einsum('ia,mij,jb->mab',Z,W,Z);b=np.einsum('ia,mij,j->ma',Z,W,Y.ravel());cov=np.linalg.inv(A);beta=np.einsum('mab,mb->ma',cov,b);chi=np.einsum('i,mij,j->m',Y.ravel(),W,Y.ravel())-np.einsum('ma,ma->m',b,beta)
 sign,lda=np.linalg.slogdet(A);assert np.all(sign>0);lp=logw-.5*(ldv+lda+chi);prob=np.exp(lp-logsumexp(lp));mu=np.einsum('ab,mb->ma',H,beta);targetcov=np.einsum('ia,mab,jb->mij',H,cov,H)+extra
 if return_cache:
  K=np.einsum('ab,mbc,ic,mij->maj',H,cov,Z,W)
  P=W-np.einsum('mia,mab,mjb->mij',np.einsum('mij,ja->mia',W,Z),cov,np.einsum('mij,ja->mia',W,Z))
  catbase=np.zeros_like(base)
  for i in range(n):catbase[2*i:2*i+2,2*i:2*i+2]=base[2*i:2*i+2,2*i:2*i+2]-Cnoise[i]
  return {'log_base':logw-.5*(ldv+lda),'P':P,'K':K,'targetcov':targetcov,'catalog_base':catbase,'catalog_common_adjustment':common-calblock,'G':G,'coords':coords,'Y':Y,'Z':Z,'extra':extra}
 choose=rng.choice(M,300000,p=prob);L=np.linalg.cholesky(targetcov[choose]);draw=mu[choose]+np.einsum('mab,mb->ma',L,rng.normal(size=(len(choose),2)))
 # Measured burst recovery errors are retained nonparametrically, including their covariance.
 be=np.array(burst_errors);be=be.mean(axis=0)+np.sqrt(2.)*(be-be.mean(axis=0));draw+=be[rng.integers(0,len(be),len(draw))]
 draw+=rng.multivariate_normal([0.,0.],np.cov(be.T)/len(be),len(draw))
 if temporal is not None:draw+=rng.multivariate_normal(temporal['target_correction_arcsec'],temporal['target_cov_arcsec2'],len(draw))
 center=np.median(draw,axis=0);quant=np.quantile(draw,[.0125,.025,.16,.5,.84,.975,.9875],axis=0)
 scatter=np.cov(draw.T);inv=np.linalg.inv(scatter);rad=np.einsum('mi,ij,mj->m',draw-center,inv,draw-center);val,vec=np.linalg.eigh(scatter);order=np.argsort(val)[::-1];val=val[order];vec=vec[:,order];pa=float(np.rad2deg(np.arctan2(vec[0,0],vec[1,0]))%180)
 regions={}
 for level in [.68,.95]:regions[str(level)]={'semi_axes_arcsec':np.sqrt(val*np.quantile(rad,level)).tolist(),'pa_east_of_north_deg':pa,'posterior_mass_check':float(np.mean(rad<=np.quantile(rad,level)))}
 # Exact inverse gnomonic at the corrected tangent coordinates.
 q=project(target)-center/3600;xx,yy=np.deg2rad(q);d0=origin.dec.rad;ra=origin.ra.rad+np.arctan2(xx,np.cos(d0)-yy*np.sin(d0));dec=np.arctan2(np.sin(d0)+yy*np.cos(d0),np.sqrt((np.cos(d0)-yy*np.sin(d0))**2+xx*xx));corrected=SkyCoord(ra*u.rad,dec*u.rad)
 jitter=[np.quantile(sx[choose],[.16,.5,.84,.95]).tolist(),np.quantile(sy[choose],[.16,.5,.84,.95]).tolist()]
 result={'status':'model-conditioned posterior; requires numerical and predictive checks','model':model,'n':n,'catalogs':catalog_kinds,'prior':'half Student t, df=3, scale '+str(prior_scale)+' arcsec for each intrinsic scatter; uniform intrinsic correlation; uniform catalogue common-correlation fraction; flat spatial coefficients','grid_n':grid_n,'correlation_nodes':corr_nodes,'measurement_covariance_inflation':2.,'temporal_transfer':temporal,'burst_empirical_mean_arcsec':be.mean(axis=0).tolist(),'quadrature_states':M,'scatter_grid_max_arcsec':scatter_max,'upper_scatter_edge_mass':float(prob[(sx>.83*scatter_max)|(sy>.83*scatter_max)].sum()),'correction_tangent_arcsec':center.tolist(),'position_deg':[corrected.ra.deg,corrected.dec.deg],'position_hmsdms':corrected.to_string('hmsdms',precision=6),'correction_quantiles_arcsec':quant.tolist(),'quantile_levels':[.0125,.025,.16,.5,.84,.975,.9875],'marginal_68_halfwidth_arcsec':((quant[4]-quant[2])/2).tolist(),'marginal_95_halfwidth_arcsec':((quant[5]-quant[1])/2).tolist(),'joint_at_least_95_rectangle_halfwidth_arcsec':((quant[6]-quant[0])/2).tolist(),'credible_ellipses':regions,'intrinsic_sigma_quantiles_16_50_84_95_arcsec':jitter,'posterior_catalogue_common_correlation_mean':float(np.sum(prob*catrho)),'source_tangent_coords_deg':coords.tolist(),'source_tangent_offsets_arcsec':Y.tolist(),'known_source_covariances_arcsec2':(Cnoise+Ccat).tolist(),'raw_burst_position_deg':burst['position_deg'],'assumptions':['spatially planar calibration field for plane model','Gaussian intrinsic spatial residuals','catalogue covariance and correlation model stated in prior','point-source template and stationary local noise for recovery errors','near-burst reference epoch with measured linear-time interpolation when supplied']}
 return result,draw

if __name__=='__main__':
 prefix=sys.argv[1] if len(sys.argv)>1 else ''
 records=json.loads(Path(prefix+'source-fits.json').read_text());burst=json.loads(Path(prefix+'burst-source-fits.json').read_text())[0];inj=json.loads(Path(prefix+'burst-injections.json').read_text());be=[r['error_arcsec'] for r in inj['calibration']]
 recovery=json.loads(Path(prefix+'injection-recoveries.json').read_text())
 for r,re in zip(records,recovery):
  errors=np.array([v['error_arcsec'] for v in re['calibration']]);r['injection_cov_arcsec2']=(2*np.cov(errors.T)*(1+1/len(errors))).tolist();r['injection_bias_correction_arcsec']=errors.mean(axis=0).tolist();r['offset_arcsec']=(np.array(r['offset_arcsec'])-errors.mean(axis=0)).tolist()
 model=sys.argv[2] if len(sys.argv)>2 else 'plane';scale=float(sys.argv[3]) if len(sys.argv)>3 else 3.;gn=int(sys.argv[4]) if len(sys.argv)>4 else 48
 cn=int(sys.argv[5]) if len(sys.argv)>5 else 5
 temporal=json.loads(Path('time-transfer.json').read_text()) if prefix.startswith('epoch') else None
 sm=float(sys.argv[6]) if len(sys.argv)>6 else 30.
 result,draw=infer(records,burst,be,model,scale,gn,corr_nodes=cn,temporal=temporal,scatter_max=sm);name=prefix+'posterior-'+model+'-scale'+str(scale)+'-grid'+str(gn)+'-corr'+str(cn)+'-max'+str(sm);Path(name+'.json').write_text(json.dumps(result,indent=2));np.save(name+'-draws.npy',draw);print(json.dumps(result,indent=2))
