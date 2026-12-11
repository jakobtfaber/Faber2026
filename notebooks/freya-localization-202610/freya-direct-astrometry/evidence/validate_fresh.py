from pathlib import Path
import json,numpy as np,pandas as pd
from scipy.stats import chi2,binomtest
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
import astropy.units as u
from psf_model import PSFFitter
Q=Path('../qualification-20261030');catalog=pd.read_pickle(Q/'nvss.pkl');catalog=catalog[catalog.flux_20_cm>5];cat=SkyCoord(catalog.ra.to_numpy()*u.deg,catalog.dec.to_numpy()*u.deg)
refs=json.loads(Path('epoch-source-fits.json').read_text());rec=json.loads(Path('epoch-injection-recoveries.json').read_text());burst=json.loads(Path('epoch-burst-source-fits.json').read_text())[0];brec=json.loads(Path('epoch-burst-injections.json').read_text());rng=np.random.default_rng(230325911);out=[]
for i,(r,old) in enumerate(list(zip(refs,rec))+[(burst,brec)]):
 with fits.open(r['image']) as hd:image=hd[0].data.squeeze()[::2,::2].copy();w=WCS(hd[0].header).celestial;scale=abs(hd[0].header['CDELT2'])*3600*2
 with fits.open(r['psf']) as hd:fitter=PSFFitter(hd[0].data.squeeze()[::2,::2],scale)
 def sky(x,y):return SkyCoord(w.pixel_to_world(2*x,2*y).icrs.frame)
 ref=SkyCoord(r['ra']*u.deg,r['dec']*u.deg);px,py=w.world_to_pixel(ref);px=float(px)/2;py=float(py)/2;cx,cy=w.world_to_pixel(cat);cx=cx/2;cy=cy/2;near=(abs(cx-px)<500)&(abs(cy-py)<500);candidates=np.c_[cx[near],cy[near]];previous=np.array([v['background_pixel'] for key in ['calibration','validation'] for v in old[key]]);points=[];trials=[]
 for attempt in range(50000):
  if len(trials)==200:break
  radius=np.sqrt(rng.uniform(200**2,800**2))/scale;angle=rng.uniform(0,2*np.pi);tx=px+radius*np.cos(angle);ty=py+radius*np.sin(angle);h=fitter.half
  if min(tx,ty)<h+5 or tx>image.shape[1]-h-5 or ty>image.shape[0]-h-5:continue
  if len(candidates) and np.min(np.hypot(candidates[:,0]-tx,candidates[:,1]-ty))*scale<100:continue
  if np.min(np.hypot(previous[:,0]-tx,previous[:,1]-ty))*scale<30:continue
  if points and np.min(np.hypot(np.array(points)[:,0]-tx,np.array(points)[:,1]-ty))*scale<25:continue
  points.append([tx,ty]);bg,bx,by=fitter.cut(image,tx,ty);fx=tx-bx;fy=ty-by;data=bg+r['amplitude']*fitter.template(0,0,fitter.gx-fx,fitter.gy-fy);fit=fitter.fit(data,fx,fy);e,n=sky(tx,ty).spherical_offsets_to(sky(tx+fit['dx'],ty+fit['dy']));trials.append({'error_arcsec':[e.arcsec,n.arcsec],'success':fit['success'],'boundary':fit['boundary'],'background_pixel':[tx,ty]})
 assert len(trials)==200
 a=np.array([v['error_arcsec'] for v in old['calibration']]);b=np.array([v['error_arcsec'] for v in trials]);cov=2*np.cov(a.T)*(1+1/len(a));q=np.einsum('ni,ij,nj->n',b-a.mean(axis=0),np.linalg.inv(cov),b-a.mean(axis=0));success=int(np.sum(q<=chi2.ppf(.95,2)));result={'source_index':i,'image':r['image'],'n':len(b),'mean_error_arcsec':b.mean(axis=0).tolist(),'cov_arcsec2':np.cov(b.T).tolist(),'fraction_inside_working_gaussian_68':float(np.mean(q<=chi2.ppf(.68,2))),'fraction_inside_working_gaussian_95':success/len(b),'binomial_undercoverage_p_diagnostic':float(binomtest(success,len(b),.95,alternative='less').pvalue),'failure_count':sum(not v['success'] or v['boundary'] for v in trials),'recoveries':trials};out.append(result);Path('fresh-validation.json').write_text(json.dumps(out,indent=2));print({k:v for k,v in result.items() if k!='recoveries'},flush=True)
