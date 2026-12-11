from pathlib import Path
import json,sys
import numpy as np,pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
import astropy.units as u
from psf_model import PSFFitter
Q=Path('../qualification-20261030');tag=sys.argv[1]
if tag=='burst':
 imagepath=Path('../230325aaag/images/frb-dirty.fits');psfpath=Path('../230325aaag/images/frb-psf.fits');sample=pd.DataFrame([{'ra':88.1875,'dec':74.20075}])
elif tag=='full':
 imagepath=Q/'voltage-wide-dirty.fits';psfpath=Q/'voltage-wide-psf.fits';sample=pd.read_csv(Q/'bridge_sample.csv')
else:imagepath=Path(tag+'-dirty.fits');psfpath=Path(tag+'-psf.fits');sample=pd.read_csv(Q/'bridge_sample.csv')
with fits.open(imagepath) as hd:image=hd[0].data.squeeze().copy();w=WCS(hd[0].header).celestial;scale=abs(hd[0].header['CDELT2'])*3600
with fits.open(psfpath) as hd:fitter=PSFFitter(hd[0].data.squeeze(),scale)
records=[]
for _,r in sample.iterrows():
 ref=SkyCoord(r.ra*u.deg,r.dec*u.deg);px,py=w.world_to_pixel(ref);px=float(px);py=float(py);cut,ix,iy=fitter.cut(image,px,py);out=fitter.fit(cut,px-ix,py-iy);pos=SkyCoord(w.pixel_to_world(px+out['dx'],py+out['dy']).icrs.frame);e,n=ref.spherical_offsets_to(pos);out.update(ra=r.ra,dec=r.dec,position_deg=[pos.ra.deg,pos.dec.deg],offset_arcsec=[e.arcsec,n.arcsec]);records.append(out)
Path(tag+'-source-fits.json').write_text(json.dumps(records,indent=2));print(json.dumps(records,indent=2))
if tag=='burst':
 rng=np.random.default_rng(230325702);trials=[];points=[];amp=records[0]['amplitude'];h=fitter.half
 for attempt in range(30000):
  if len(trials)==400:break
  radius=np.sqrt(rng.uniform(200**2,800**2))/scale;angle=rng.uniform(0,2*np.pi);tx=px+radius*np.cos(angle);ty=py+radius*np.sin(angle)
  if min(tx,ty)<h+5 or tx>image.shape[1]-h-5 or ty>image.shape[0]-h-5:continue
  if points and np.min(np.hypot(np.array(points)[:,0]-tx,np.array(points)[:,1]-ty))*scale<25:continue
  points.append([tx,ty]);bg,bx,by=fitter.cut(image,tx,ty);fx=tx-bx;fy=ty-by;injected=bg+amp*fitter.template(0,0,fitter.gx-fx,fitter.gy-fy);r=fitter.fit(injected,fx,fy);truth=SkyCoord(w.pixel_to_world(tx,ty).icrs.frame);recovered=SkyCoord(w.pixel_to_world(tx+r['dx'],ty+r['dy']).icrs.frame);e,n=truth.spherical_offsets_to(recovered);trials.append({'error_arcsec':[e.arcsec,n.arcsec],'success':r['success'],'boundary':r['boundary'],'background_pixel':[tx,ty]})
 assert len(trials)==400
 a=np.array([r['error_arcsec'] for r in trials]);result={'calibration':trials[:200],'validation':trials[200:],'median_error_arcsec':np.median(a,axis=0).tolist(),'cov_arcsec2':np.cov(a.T).tolist(),'failure_count':sum(not r['success'] or r['boundary'] for r in trials)}
 Path('burst-injections.json').write_text(json.dumps(result,indent=2));print('Burst empirical sigma',np.std(a,axis=0,ddof=1),'failures',result['failure_count'],flush=True)
