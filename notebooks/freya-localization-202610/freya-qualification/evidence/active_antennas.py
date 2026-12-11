from casatools import table
from pathlib import Path
import numpy as np,json
D=Path('/media/ubuntu/data/localization_processing/230325aaag');out={}
for name in ['field.ms','frb_bp.ms','2023-03-25_J0501+7128.ms']:
 t=table();t.open(str(D/name),nomodify=True)
 a=t.getcol('ANTENNA1');b=t.getcol('ANTENNA2');uv=t.getcol('UVW');active=np.unique(np.r_[a,b]);t.close()
 t.open(str(D/name/'ANTENNA'),nomodify=True);names=t.getcol('NAME');t.close()
 print(name,'ACTIVE',names[active].tolist(),'baseline max',np.max(np.linalg.norm(uv,axis=0)))
 out[name]={'active':names[active].tolist(),'max_baseline_m':float(np.max(np.linalg.norm(uv,axis=0)))}
Path('active-antennas.json').write_text(json.dumps(out,indent=2))
