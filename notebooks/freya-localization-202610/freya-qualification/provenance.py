from pathlib import Path
import json,hashlib,sys,platform
import numpy,scipy,astropy,pandas
root=Path('/media/ubuntu/data/localization_processing/230325aaag')
def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
records=[]
for folder in ['230325aaag_full.ms','230325aaag.B0']:
 for p in sorted((root/folder).rglob('*')):
  if p.is_file() and p.name!='table.lock':records.append({'path':str(p),'size':p.stat().st_size,'sha256':digest(p)})
for pattern in ['*.py','*.csv','*.json','*.md','*-centralbeam-image.fits','*-dirty.fits','*-psf.fits']:
 for p in sorted(Path('.').glob(pattern)):
  if p.name in ['provenance.json','verification.json']:continue
  records.append({'path':str(p),'size':p.stat().st_size,'sha256':digest(p)})
out={'python':sys.version,'executable':sys.executable,'platform':platform.platform(),'packages':{m.__name__:m.__version__ for m in [numpy,scipy,astropy,pandas]},'wsclean':'2.6 (2018-06-11), from execution logs','scope':'Input identity and reproducibility receipt, not raw-data certification','field_source_hashes':'field-copy-hashes.json','files':records}
Path('provenance.json').write_text(json.dumps(out,indent=2))
print('Hashed',len(records),'files')
