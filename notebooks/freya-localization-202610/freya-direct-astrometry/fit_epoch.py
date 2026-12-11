from pathlib import Path
import json
import numpy as np,pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
import astropy.units as u
from psf_model import PSFFitter
Q=Path('../qualification-20261030');sample=pd.read_csv(Q/'bridge_sample.csv');catalog=pd.read_pickle(Q/'nvss.pkl');catalog=catalog[catalog.flux_20_cm>5];cat=SkyCoord(catalog.ra.to_numpy()*u.deg,catalog.dec.to_numpy()*u.deg)
rng=np.random.default_rng(230325704);records=[];recoveries=[]
rows=[('epoch-ref-'+str(i),r.ra,r.dec,r.ra_error*15*np.cos(np.deg2rad(r.dec)),r.dec_error,200) for i,r in sample.iterrows()]
for idx,(tag,ra,dec,er,en,count) in enumerate(rows):
 with fits.open(tag+'-image.fits') as hd:image=hd[0].data.squeeze()[::2,::2].copy();w=WCS(hd[0].header).celestial;scale=abs(hd[0].header['CDELT2'])*3600*2
 with fits.open(tag+'-psf.fits') as hd:fitter=PSFFitter(hd[0].data.squeeze()[::2,::2],scale)
 def sky(px,py):return SkyCoord(w.pixel_to_world(2*px,2*py).icrs.frame)
 ref=SkyCoord(ra*u.deg,dec*u.deg);px,py=w.world_to_pixel(ref);px=float(px)/2;py=float(py)/2;cut,ix,iy=fitter.cut(image,px,py);r=fitter.fit(cut,px-ix,py-iy);pos=sky(px+r['dx'],py+r['dy']);e,n=ref.spherical_offsets_to(pos);r.update(ra=ra,dec=dec,position_deg=[pos.ra.deg,pos.dec.deg],offset_arcsec=[e.arcsec,n.arcsec],catalog_error_arcsec=[er,en],image=tag+'-image.fits',psf=tag+'-psf.fits',sampling='Every second pixel of 1 arcsec images; WCS evaluated at twice fitted coordinates; 2 arcsec working scale')
 print('FIT',tag,json.dumps(r),flush=True)
 cx,cy=w.world_to_pixel(cat);cx=cx/2;cy=cy/2;near=(abs(cx-px)<500)&(abs(cy-py)<500);candidates=np.c_[cx[near],cy[near]];points=[];trials=[]
 for attempt in range(30000):
  if len(trials)==count:break
  radius=np.sqrt(rng.uniform(200**2,800**2))/scale;angle=rng.uniform(0,2*np.pi);tx=px+radius*np.cos(angle);ty=py+radius*np.sin(angle);h=fitter.half
  if min(tx,ty)<h+5 or tx>image.shape[1]-h-5 or ty>image.shape[0]-h-5:continue
  if len(candidates) and np.min(np.hypot(candidates[:,0]-tx,candidates[:,1]-ty))*scale<100:continue
  if points and np.min(np.hypot(np.array(points)[:,0]-tx,np.array(points)[:,1]-ty))*scale<25:continue
  points.append([tx,ty]);bg,bx,by=fitter.cut(image,tx,ty);fx=tx-bx;fy=ty-by;data=bg+r['amplitude']*fitter.template(0,0,fitter.gx-fx,fitter.gy-fy);s=fitter.fit(data,fx,fy);e,n=sky(tx,ty).spherical_offsets_to(sky(tx+s['dx'],ty+s['dy']));trials.append({'error_arcsec':[e.arcsec,n.arcsec],'success':s['success'],'boundary':s['boundary'],'background_pixel':[tx,ty]})
 assert len(trials)==count
 errors=np.array([a['error_arcsec'] for a in trials]);r.update(injection_cov_arcsec2=np.cov(errors.T).tolist(),injection_median_error_arcsec=np.median(errors,axis=0).tolist(),injection_std_arcsec=np.std(errors,axis=0,ddof=1).tolist(),injection_failure_count=sum(not t['success'] or t['boundary'] for t in trials))
 print('RECOVERY',tag,json.dumps(r),flush=True)
 if tag=='local-burst':
  Path('local-burst-source-fits.json').write_text(json.dumps([r],indent=2));Path('local-burst-injections.json').write_text(json.dumps({'calibration':trials[:200],'validation':trials[200:],'cov_arcsec2':r['injection_cov_arcsec2'],'failure_count':r['injection_failure_count']},indent=2))
 else:
  records.append(r);recoveries.append({'source_index':idx,'calibration':trials[:100],'validation':trials[100:]});Path('epoch-source-fits.json').write_text(json.dumps(records,indent=2));Path('epoch-injection-recoveries.json').write_text(json.dumps(recoveries,indent=2))

import shutil
for name in ['burst-source-fits.json','burst-injections.json']:shutil.copyfile('local-'+name,'epoch-'+name)
