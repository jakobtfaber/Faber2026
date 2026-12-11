import os,time,json,subprocess,sys
from pathlib import Path
PY=sys.executable
for pid in [11805,23463]:
 while Path('/proc/'+str(pid)).exists(): time.sleep(5)
for tag in ['field','voltage']:
 stem=tag+'-wide'
 if 'Writing restored image... DONE' not in Path(stem+'.log').read_text():
  raise RuntimeError('Imaging did not finish: '+stem)
 beams=json.loads(Path('wide-beam-check.json').read_text())
 beam=next(r['central_beam_shape_arcsec_deg'] for r in beams if r['image']==stem)
 beam[2]%=180
 cmd=['wsclean','-j','4','-beam-shape']+list(map(str,beam))+['-restore',stem+'-residual.fits',stem+'-model.fits',stem+'-centralbeam-image.fits']
 with open(tag+'-restore.log','w') as log: subprocess.run(cmd,stdout=log,stderr=subprocess.STDOUT,check=True)
 for image,label in [(stem+'-centralbeam-image.fits',tag),(stem+'-dirty.fits',tag+'-dirty')]:
  with open(label+'-measurements.log','w') as log: subprocess.run([PY,'measure_catalog.py',image,label],stdout=log,stderr=subprocess.STDOUT,check=True)
for script,logname in [('evaluate_local.py','local-validation.log'),('compare_transfer.py','transfer-validation.log')]:
 with open(logname,'w') as log: subprocess.run([PY,script],stdout=log,stderr=subprocess.STDOUT,check=True)
Path('image-processing-complete.json').write_text(json.dumps({'status':'completed','time_utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())},indent=2))
