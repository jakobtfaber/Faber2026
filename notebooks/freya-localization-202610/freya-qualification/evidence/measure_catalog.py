import sys,json
from pathlib import Path
import numpy as np,pandas as pd
from astropy.io import fits
from astropy.wcs import WCS
from astropy.coordinates import SkyCoord
from astropy.modeling import models,fitting
import astropy.units as u
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
sys.path.insert(0,str(Path('../revision-20261030').resolve()))
from localization import peak_position
sample=pd.read_csv(sys.argv[3] if len(sys.argv)>3 else 'frozen_sample.csv')
imagepath=Path(sys.argv[1]);tag=sys.argv[2]
with fits.open(imagepath) as hd:
 image=hd[0].data.squeeze().copy();header=hd[0].header;w=WCS(header).celestial
scale=abs(header['CDELT2'])*3600
bmaj=header['BMAJ']*3600;bmin=header['BMIN']*3600;pa=np.deg2rad(header['BPA'])
beam=np.sqrt([(bmaj*np.sin(pa))**2+(bmin*np.cos(pa))**2,(bmaj*np.cos(pa))**2+(bmin*np.sin(pa))**2])
fig,axes=plt.subplots(3,4,figsize=(14,11));out=[]
for (_,r),ax in zip(sample.iterrows(),axes.flat):
 ref=SkyCoord(r.ra*u.deg,r.dec*u.deg)
 row=r.to_dict();px,py=w.world_to_pixel(ref);ix,iy=int(round(float(px))),int(round(float(py)))
 row['image']=str(imagepath);row['status']='unmeasured'
 try:
  pos,offset,amp,pixel,cut=peak_position(imagepath,ref,int(round(80/scale)))
  width=int(round(120/scale));local=image[max(0,iy-width):iy+width+1,max(0,ix-width):ix+width+1]
  gy,gx=np.indices(local.shape);radius=np.hypot(gx-(float(px)-max(0,ix-width)),gy-(float(py)-max(0,iy-width)))*scale
  noise=local[(radius>50)&(radius<120)]
  rms=1.4826*np.median(np.abs(noise-np.median(noise)))
  snr=(amp-np.median(noise))/rms
  caterr=np.array([r.ra_error*15*np.cos(np.deg2rad(r.dec)),r.dec_error])
  measerr=beam/(2*snr)
  row.update(east=float(offset[0]),north=float(offset[1]),amplitude=amp,rms=rms,snr=snr,
             east_error=np.hypot(caterr[0],measerr[0]),north_error=np.hypot(caterr[1],measerr[1]),
             status='eligible' if snr>=10 else 'low_snr')
  ax.imshow(cut,origin='lower');ax.plot(float(px)-np.floor(float(px))+cut.shape[1]//2,float(py)-np.floor(float(py))+cut.shape[0]//2,'r+')
  ax.set_title('%.4f %.4f\n%s S/N %.1f'%(r.ra,r.dec,r.role,snr))
 except (ValueError,RuntimeError) as exc:
  row['status']=str(exc);ax.set_title('%.4f %.4f\n%s'%(r.ra,r.dec,str(exc)[:30]))
 out.append(row)
for ax in axes.flat[len(out):]:ax.axis('off')
plt.tight_layout();fig.savefig(tag+'-sources.svg');fig.savefig(tag+'-sources.png',dpi=120)
pd.DataFrame(out).to_csv(tag+'-measurements.csv',index=False)
print('BEAM',beam,'PIXEL_SCALE',scale,'BEAM_PIXELS',beam/scale)
for r in out:print({k:r.get(k) for k in ['ra','dec','role','status','east','north','snr']})
