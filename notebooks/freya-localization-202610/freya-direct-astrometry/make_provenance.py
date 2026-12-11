from pathlib import Path
import hashlib,json,sys,platform,importlib.metadata as md
root=Path('.')
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(8*1024*1024),b''):h.update(b)
 return h.hexdigest()
files=set(root.glob('*.py'))|set(root.glob('*.json'))|set(root.glob('*.txt'))|set(root.glob('*.md'))|set(root.glob('*.tex'))|set(root.glob('*.bib'))|set(root.glob('epoch-ref-*-image.fits'))|set(root.glob('epoch-ref-*-psf.fits'))|set(root.glob('local-burst-*.fits'))|set(root.glob('epochmix-posterior-plane-scale10.0-grid96-corr7-max100.0-draws.npy'))
files={p for p in files if p.name not in ('provenance.json','verification.json')}
versions={}
for name in ['numpy','scipy','astropy','pandas','casatasks','casatools','nbformat','nbconvert']:
 try:versions[name]=md.version(name)
 except md.PackageNotFoundError:versions[name]='not recorded'
old=Path('../revision-20261030/freya_localization_revised.ipynb');digest=sha(old);assert digest=='5ab3bc81bbb4c3aa0f23b8fe73e00c93b99d7f5830c68fea7b7136ec475d99e9'
out={'python':sys.version,'platform':platform.platform(),'packages':versions,'original_revised_notebook_preserved_sha256':digest,'files':{str(p):{'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(files)}}
Path('provenance.json').write_text(json.dumps(out,indent=2));print('Hashed',len(files),'artifacts; original notebook unchanged')
