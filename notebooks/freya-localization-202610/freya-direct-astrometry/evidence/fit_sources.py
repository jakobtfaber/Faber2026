"""Direct dirty-image PSF astrometry with real-background injection controls."""
from pathlib import Path
import json,sys
import numpy as np,pandas as pd
from scipy.ndimage import map_coordinates,spline_filter
from scipy.optimize import least_squares
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
import astropy.units as u
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
Q=Path('../qualification-20261030')
imagepath=Q/'voltage-wide-dirty.fits'
with fits.open(imagepath) as hd:image=hd[0].data.squeeze().copy();w=WCS(hd[0].header).celestial;scale=abs(hd[0].header['CDELT2'])*3600
with fits.open(Q/'voltage-wide-psf.fits') as hd:
 a=hd[0].data.squeeze();cy,cx=np.unravel_index(np.argmax(a),a.shape);psf=a[cy-60:cy+61,cx-60:cx+61].copy()
psf/=psf[60,60];coef=spline_filter(psf,order=3)
sample=pd.read_csv(Q/'bridge_sample.csv');catalog=pd.read_pickle(Q/'nvss.pkl');catalog=catalog[catalog.flux_20_cm>5]
cp=SkyCoord(catalog.ra.to_numpy()*u.deg,catalog.dec.to_numpy()*u.deg);catx,caty=w.world_to_pixel(cp);catpix=np.c_[catx,caty]
half=20;gy,gx=np.mgrid[-half:half+1,-half:half+1];mask=gx*gx+gy*gy<=15**2

def template(dx,dy,x,y):return map_coordinates(coef,[60+y-dy,60+x-dx],order=3,prefilter=False,mode='constant')
def fit_patch(data,fx=0.,fy=0.):
 x=(gx-fx)[mask];y=(gy-fy)[mask];d=data[mask];background=np.median(d)
 near=(abs(x)<4)&(abs(y)<4);amplitude=max(np.max(d[near])-background,1e-12);norm=amplitude
 k=np.argmax(np.where(near,d,-np.inf));initial=[float(x[k]),float(y[k]),1,background/norm,0,0]
 def model(p):return p[2]*template(p[0],p[1],x,y)+p[3]+p[4]*x/15+p[5]*y/15
 r=least_squares(lambda p:model(p)-d/norm,initial,bounds=([-4,-4,0,-np.inf,-np.inf,-np.inf],[4,4,np.inf,np.inf,np.inf,np.inf]),xtol=1e-10,ftol=1e-10,gtol=1e-10,max_nfev=150)
 p=r.x;residual=(d/norm-model(p))*norm
 return {'dx':float(p[0]),'dy':float(p[1]),'amplitude':float(p[2]*norm),'success':bool(r.success),'boundary':bool(max(abs(p[:2]))>3.95),'nfev':r.nfev,'residual_mad':float(1.4826*np.median(abs(residual-np.median(residual)))),'residual_fraction':float(np.sqrt(np.mean(residual**2))/(p[2]*norm))},model(p)*norm,residual

def cut_at(px,py):
 ix=int(round(float(px)));iy=int(round(float(py)));return image[iy-half:iy+half+1,ix-half:ix+half+1].copy(),ix,iy

def sky_offset(px,py,dx,dy,ref):
 pos=SkyCoord(w.pixel_to_world(px+dx,py+dy).icrs.frame);east,north=ref.spherical_offsets_to(pos);return [float(east.arcsec),float(north.arcsec)]

rng=np.random.default_rng(230325701);records=[];recoveries=[];fig,axes=plt.subplots(len(sample),3,figsize=(10,3*len(sample)))
for i,row in sample.iterrows():
 ref=SkyCoord(row.ra*u.deg,row.dec*u.deg);px,py=w.world_to_pixel(ref);px=float(px);py=float(py);cut,ix,iy=cut_at(px,py)
 fit,model,residual=fit_patch(cut,px-ix,py-iy);fit.update(ra=row.ra,dec=row.dec,offset_arcsec=sky_offset(px,py,fit['dx'],fit['dy'],ref),catalog_error_arcsec=[row.ra_error*15*np.cos(np.deg2rad(row.dec)),row.dec_error])
 for ax,data,title in zip(axes[i],[cut,np.where(mask,np.nan,0).astype(float),np.where(mask,np.nan,0).astype(float)],['data','PSF fit','residual']):
  if title=='PSF fit':data[mask]=model
  if title=='residual':data[mask]=residual
  ax.imshow(data,origin='lower');ax.set_title(str(i)+' '+title)
 points=[];trials=[];attempts=0
 nearcat=catpix[(abs(catpix[:,0]-px)<350)&(abs(catpix[:,1]-py)<350)]
 while len(points)<200 and attempts<20000:
  attempts+=1;radius=np.sqrt(rng.uniform(200**2,1000**2))/scale;angle=rng.uniform(0,2*np.pi);tx=px+radius*np.cos(angle);ty=py+radius*np.sin(angle)
  if min(tx,ty)<half+5 or tx>image.shape[1]-half-5 or ty>image.shape[0]-half-5:continue
  if len(nearcat) and np.min(np.hypot(nearcat[:,0]-tx,nearcat[:,1]-ty))*scale<100:continue
  if points and np.min(np.hypot(np.array(points)[:,0]-tx,np.array(points)[:,1]-ty))*scale<30:continue
  points.append((tx,ty));bg,bx,by=cut_at(tx,ty);fx=tx-bx;fy=ty-by
  injected=bg+fit['amplitude']*template(0,0,gx-fx,gy-fy)
  r,_,_=fit_patch(injected,fx,fy);truth=SkyCoord(w.pixel_to_world(tx,ty).icrs.frame)
  trials.append({'error_arcsec':sky_offset(tx,ty,r['dx'],r['dy'],truth),'success':r['success'],'boundary':r['boundary'],'amplitude_ratio':r['amplitude']/fit['amplitude'],'background_pixel':[tx,ty]})
 if len(trials)!=200:raise RuntimeError('Insufficient distinct injection positions')
 errors=np.array([t['error_arcsec'] for t in trials]);fit['injection_median_error_arcsec']=np.median(errors,axis=0).tolist();fit['injection_std_arcsec']=np.std(errors,axis=0,ddof=1).tolist();fit['injection_cov_arcsec2']=np.cov(errors.T).tolist();fit['injection_failure_count']=sum(not t['success'] or t['boundary'] for t in trials);fit['recovery_error_quantiles_arcsec']=np.quantile(errors,[.025,.16,.5,.84,.975],axis=0).tolist()
 records.append(fit);recoveries.append({'source_index':int(i),'calibration':trials[:100],'validation':trials[100:]});print(json.dumps(fit),flush=True)
 Path('source-fits.json').write_text(json.dumps(records,indent=2));Path('injection-recoveries.json').write_text(json.dumps(recoveries,indent=2))
fig.tight_layout();fig.savefig('source-psf-fits.svg');fig.savefig('source-psf-fits.png',dpi=120)
Path('fit-configuration.json').write_text(json.dumps({'image':str(imagepath),'psf':str(Q/'voltage-wide-psf.fits'),'seed':230325701,'fit_radius_arcsec':15*scale,'position_bound_arcsec':4*scale,'injections_per_source':200,'background_radius_arcsec':[200,1000],'catalog_exclusion_arcsec':100,'injection_spacing_arcsec':30,'notes':'Ordinary least squares PSF fit; correlated-noise errors measured by injection, not optimizer curvature. All injected failures retained. Template correctness remains a physical assumption.'},indent=2))
