from pathlib import Path
import hashlib,json
from casatasks import tclean,exportfits
source=Path('/media/ubuntu/data/localization_processing/230325aaag/field.ms')
copy=Path('field.ms')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
manifest=[]
for p in sorted(source.rglob('*')):
 if p.is_file() and p.name!='table.lock':
  rel=p.relative_to(source);a=sha(p);b=sha(copy/rel)
  assert a==b,str(rel)
  manifest.append({'path':str(rel),'sha256':a})
Path('field-copy-hashes.json').write_text(json.dumps(manifest,indent=2))
print('Verified unmodified private copy',flush=True)
tclean(vis='field.ms',imagename='freya-field-casa',datacolumn='data',imsize=[4096,4096],cell=['3arcsec','3arcsec'],
 phasecenter='J2000 05h52m45s +74d12m02.7s',uvrange='>0.2klambda',weighting='briggs',robust=.5,
 gridder='wproject',wprojplanes=32,specmode='mfs',stokes='I',niter=1000,threshold='0.002Jy',interactive=False,pblimit=0.0,savemodel='none')
for kind in ['image','residual','psf']:
 exportfits(imagename='freya-field-casa.'+kind,fitsimage='freya-field-casa-'+kind+'.fits')
print('IMAGING COMPLETE',flush=True)
