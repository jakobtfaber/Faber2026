from casatools import table
import numpy as np,json
p='/media/ubuntu/data/localization_processing/230325aaag/field.ms'
t=table();t.open(p,nomodify=True);q=t.query('ANTENNA1==99 || ANTENNA2==99')
f=q.getcol('FLAG');r={'antenna':'100','rows':q.nrows(),'flagged_fraction':float(f.mean())};q.close();t.close()
print(json.dumps(r));open('extra-antenna.json','w').write(json.dumps(r,indent=2))
