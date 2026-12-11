from casatools import table
from pathlib import Path
import numpy as np,json
D=Path('/media/ubuntu/data/localization_processing/230325aaag');out={}
for name in ['field.ms','frb_bp.ms','2023-03-25_J0501+7128.ms','230325aaag.B0']:
 r={}
 for sub in ['ANTENNA','SPECTRAL_WINDOW','FIELD']:
  t=table();t.open(str(D/name/sub),nomodify=True)
  for col in {'ANTENNA':['NAME','POSITION'],'SPECTRAL_WINDOW':['CHAN_FREQ'],'FIELD':['PHASE_DIR']}[sub]:
   if col in t.colnames():r[sub+'_'+col]=t.getcol(col).tolist()
  if sub=='FIELD':r['direction_metadata']=t.getcolkeywords('PHASE_DIR')
  t.close()
 out[name]=r
print('Antenna names field',out['field.ms']['ANTENNA_NAME'])
print('Antenna names burst',out['frb_bp.ms']['ANTENNA_NAME'])
for name,r in out.items():
 print(name,'frequencies shape',np.shape(r.get('SPECTRAL_WINDOW_CHAN_FREQ')),'frame',r.get('direction_metadata'))
for col in ['ANTENNA_NAME','ANTENNA_POSITION','SPECTRAL_WINDOW_CHAN_FREQ']:
 a=out['field.ms'][col];b=out['frb_bp.ms'][col]
 print('FIELD vs BURST',col,'shapes',np.shape(a),np.shape(b),'equal',a==b)
Path('transfer-metadata.json').write_text(json.dumps(out,indent=2,default=lambda x:x.tolist()))
