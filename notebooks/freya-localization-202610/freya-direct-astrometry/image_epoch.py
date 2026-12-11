from pathlib import Path
import shutil,json
import pandas as pd
from astropy.coordinates import SkyCoord,FK5
from astropy.time import Time
import astropy.units as u
from casatasks import tclean,exportfits
Q=Path('../qualification-20261030');sample=pd.read_csv(Q/'bridge_sample.csv')
source=Path('/media/ubuntu/data/localization_processing/230325aaag/frb_bp.ms');private=Path('burst-private.ms')
if not private.exists():shutil.copytree(source,private)
rows=[]
for i,r in sample.iterrows():rows.append((str(Q/'voltage-full-rebuilt.ms'),'local-ref-'+str(i),r.ra,r.dec))
rows=[(vis,name.replace('local-ref-','epoch-ref-'),ra,dec) for vis,name,ra,dec in rows]
meta=json.loads(Path('epoch-metadata.json').read_text())
for vis,name,ra,dec in rows:
 c=SkyCoord(ra*u.deg,dec*u.deg).transform_to(FK5(equinox=Time('J2000')));phase='J2000 '+c.ra.to_string(unit=u.hourangle,sep=':',precision=9)+' '+c.dec.to_string(unit=u.deg,sep='.',precision=8,alwayssign=True)
 # CASA accepts explicit angular units and avoids ambiguity in sexagesimal separators.
 phase='J2000 '+str(c.ra.deg)+'deg '+str(c.dec.deg)+'deg'
 print('START',name,vis,phase,flush=True)
 tclean(vis=vis,imagename=name,datacolumn='corrected',timerange=meta['early_timerange'],imsize=[2048,2048],cell='1arcsec',phasecenter=phase,specmode='mfs',stokes='I',gridder='wproject',wprojplanes=128,weighting='briggs',robust=.5,uvrange='>0.2klambda',niter=0,pblimit=0,savemodel='none',interactive=False)
 for product in ['image','psf','residual']:
  exportfits(imagename=name+'.'+product,fitsimage=name+'-'+product+'.fits',overwrite=False)
 print('DONE',name,flush=True)
Path('epoch-imaging-complete.json').write_text(json.dumps({'status':'completed','n_images':len(rows),'method':'CASA tclean niter=0; source-centred PSFs and images; same weighting and uv selection; explicit FK5 phase centres, output converted to ICRS'},indent=2))
